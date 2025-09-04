
# -*- coding: utf-8 -*-
{
    "name": "CRM Estapas controladas",
    "version": "18.0",
    "summary": "Condiciones para cambio de etapa en CRM: exige nota y actividad; crea cotización en 'Presupuesto enviado'.",
    "author": "Teves",
    "website": "https://example.com",
    "category": "Sales/CRM",
    "license": "OPL-1",
    "depends": [
        "crm",
        "sale_management",
        "sale_crm",
        "mail"
    ],
    "data": [
        "views/crm_lead_views.xml",
        "security/ir.model.access.csv"
    ],
    "installable": True,
    "application": False,
}
