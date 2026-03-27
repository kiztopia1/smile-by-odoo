# -*- coding: utf-8 -*-

from odoo import fields, models


class DentalProcedure(models.Model):
    _name = 'dental.procedure'
    _description = 'Dental procedure'
    _order = 'code'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    duration_minutes = fields.Integer(string='Duration (min)', default=30)
    product_id = fields.Many2one(
        'product.product',
        string='Product for invoicing',
        domain="[('sale_ok', '=', True)]",
        help='Product used when creating quotations from treatment lines.',
    )
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('dental_procedure_code_unique', 'unique(code)', 'Procedure code must be unique.'),
    ]
