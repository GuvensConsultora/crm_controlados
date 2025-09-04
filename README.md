
# crm_stage_guards

Módulo Odoo 18 para **condicionar cambios de etapa en CRM**:
- Exige **nota** en chatter posterior al último cambio de etapa.
- Exige **actividad** con `date_deadline`.
- Si la etapa destino es **"Presupuesto enviado"**, **crea** una cotización en borrador ligada a la oportunidad.
- Campo de auditoría `last_stage_change`.

## Instalación
1. Copia la carpeta `crm_stage_guards` a tus addons.
2. Actualiza la lista de apps y instala.
3. Version manifest: `18.0` (requerido por Odoo 18).

## Pruebas rápidas
- Intenta cambiar etapa sin nota: debería bloquear con `ValidationError`.
- Agrega una nota y una actividad con fecha límite: el cambio debería permitir.
- Cambia a "Presupuesto enviado": se crea una `sale.order` en borrador asociada.

## Revertir
- Desinstala el módulo o establece el contexto `skip_guard=True` al escribir si necesitas omitir la validación en scripts técnicos.
