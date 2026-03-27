# -*- coding: utf-8 -*-

from odoo import fields, models


class DentalOperatory(models.Model):
    _name = 'dental.operatory'
    _description = 'Dental operatory (chair / room)'
    _order = 'sequence, name'

    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    color = fields.Integer(string='Color index', default=0)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        default=lambda self: self.env.company,
    )
