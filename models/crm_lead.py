
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class CrmLead(models.Model):
    _inherit = "crm.lead"

    last_stage_change = fields.Datetime(
        string="Último cambio de etapa",
        help="Marca de tiempo para validar notas/actividades recientes.",
        default=lambda self: fields.Datetime.now(),
        readonly=True,
        copy=False,
        tracking=True,
    )

    # -------- Helpers de validación --------
    def _has_recent_note(self):
        """True si existe una nota (mail.message tipo 'comment') posterior al último cambio de etapa."""
        self.ensure_one()
        domain = [
            ("model", "=", "crm.lead"),
            ("res_id", "=", self.id),
            ("message_type", "=", "comment"),
        ]
        if self.last_stage_change:
            domain.append(("date", ">", self.last_stage_change))
        return bool(self.env["mail.message"].search_count(domain))

    def _has_any_activity_with_deadline(self):
        """True si existe al menos una actividad con fecha límite."""
        self.ensure_one()
        return bool(self.env["mail.activity"].search_count([
            ("res_model", "=", "crm.lead"),
            ("res_id", "=", self.id),
            ("date_deadline", "!=", False),
        ]))

    def _is_budget_sent_stage(self, stage_id):
        """Detecta si la etapa destino se llama 'Presupuesto enviado' (case-insensitive)."""
        stage = self.env["crm.stage"].browse(stage_id)
        return bool(stage) and ((stage.name or "").strip().lower() == "presupuesto enviado" )

    def _ensure_quotation_exists_or_create(self):
        """Crea (o reutiliza) una cotización en borrador para la oportunidad.
        Requiere partner_id. Lanza ValidationError si falta.
        """
        self.ensure_one()
        SaleOrder = self.env["sale.order"]
        existing = SaleOrder.search([
            ("opportunity_id", "=", self.id),
            ("state", "in", ["draft", "sent"]),
        ], limit=1)
        if existing:
            return existing

        if not self.partner_id:
            raise ValidationError(_("Debe asignar un Cliente antes de pasar a 'Presupuesto enviado'."))

        vals = {
            "partner_id": self.partner_id.id,
            "opportunity_id": self.id,
            "origin": self.name or _("Oportunidad %s") % self.id,
            "team_id": self.team_id.id if self.team_id else False,
            "campaign_id": self.campaign_id.id if self.campaign_id else False,
            "medium_id": self.medium_id.id if self.medium_id else False,
            "source_id": self.source_id.id if self.source_id else False,
        }
        so = SaleOrder.create(vals)
        # evidencia en chatter
        self.message_post(body=_("Cotización creada automáticamente: %s") % so.name)
        return so

    @api.model
    def create(self, vals):
        vals.setdefault("last_stage_change", fields.Datetime.now())
        return super().create(vals)

    def write(self, vals):
        # Evitar recursión cuando actualizamos last_stage_change internamente
        if self.env.context.get("skip_guard"):
            return super().write(vals)

        if "stage_id" in vals:
            target_stage_id = vals.get("stage_id")
            for lead in self:
                # 1) Exigir nota reciente
                if not lead._has_recent_note():
                    raise ValidationError(_("Debe registrar una nota en la oportunidad antes de cambiar de etapa."))
                # 2) Exigir al menos una actividad con fecha límite
                if not lead._has_any_activity_with_deadline():
                    raise ValidationError(_("Debe existir al menos una actividad con fecha de vencimiento antes de cambiar de etapa."))
                # 3) Si la etapa es 'Presupuesto enviado', garantizar cotización
                if lead._is_budget_sent_stage(target_stage_id):
                    lead._ensure_quotation_exists_or_create()

        res = super().write(vals)

        # Si la etapa cambió, actualizar marca de tiempo sin disparar validaciones nuevamente
        if "stage_id" in vals:
            super(CrmLead, self.with_context(skip_guard=True)).write({"last_stage_change": fields.Datetime.now()})
        return res
