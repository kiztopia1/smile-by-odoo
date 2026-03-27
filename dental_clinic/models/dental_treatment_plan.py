# -*- coding: utf-8 -*-

import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class DentalTreatmentPlan(models.Model):
    _name = 'dental.treatment.plan'
    _description = 'Dental treatment plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc, id desc'

    name = fields.Char(required=True, default='New', copy=False, tracking=True)
    partner_id = fields.Many2one(
        'res.partner',
        string='Patient',
        required=True,
        ondelete='restrict',
        tracking=True,
        domain=[('is_company', '=', False)],
    )
    dentist_id = fields.Many2one(
        'hr.employee',
        string='Responsible dentist',
        ondelete='set null',
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('done', 'Done'),
        ],
        default='draft',
        required=True,
        tracking=True,
    )
    line_ids = fields.One2many('dental.treatment.line', 'plan_id', string='Lines')
    sale_order_id = fields.Many2one('sale.order', string='Quotation / order', copy=False)
    company_id = fields.Many2one(
        'res.company',
        required=True,
        default=lambda self: self.env.company,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('dental.treatment.plan') or 'New'
        return super().create(vals_list)

    def action_open_sale_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Create quotation'),
            'res_model': 'dental.treatment.plan.sale.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_plan_id': self.id},
        }

    def action_view_sale_order(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Sales order'),
            'res_model': 'sale.order',
            'view_mode': 'form',
            'res_id': self.sale_order_id.id,
        }


class DentalTreatmentLine(models.Model):
    _name = 'dental.treatment.line'
    _description = 'Dental treatment line'

    plan_id = fields.Many2one(
        'dental.treatment.plan',
        required=True,
        ondelete='cascade',
    )
    tooth_id = fields.Many2one('dental.tooth', string='Tooth (FDI)', ondelete='restrict')
    tooth_fdi = fields.Char(
        string='FDI code',
        help='Permanent tooth FDI code (11–48) if not chosen from the list.',
    )
    procedure_id = fields.Many2one('dental.procedure', required=True, ondelete='restrict')
    quantity = fields.Float(default=1.0, required=True)
    state = fields.Selection(
        [
            ('planned', 'Planned'),
            ('done', 'Done'),
            ('billed', 'Billed'),
        ],
        default='planned',
        required=True,
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        compute='_compute_product_id',
        store=True,
        readonly=False,
    )

    @api.depends('procedure_id', 'procedure_id.product_id')
    def _compute_product_id(self):
        for line in self:
            line.product_id = line.procedure_id.product_id

    @api.constrains('tooth_fdi')
    def _check_tooth_fdi(self):
        pat = re.compile(r'^(1[1-8]|2[1-8]|3[1-8]|4[1-8])$')
        for line in self:
            if line.tooth_fdi and not pat.match(line.tooth_fdi):
                raise ValidationError(_('FDI code must be a valid permanent tooth number (11–48).'))
