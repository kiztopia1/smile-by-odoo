# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import UserError


class DentalTreatmentPlanSaleWizard(models.TransientModel):
    _name = 'dental.treatment.plan.sale.wizard'
    _description = 'Create sale order from treatment plan'

    plan_id = fields.Many2one('dental.treatment.plan', required=True, ondelete='cascade')
    include_planned = fields.Boolean(string='Include planned lines', default=True)
    include_done = fields.Boolean(string='Include done lines', default=True)

    def action_create_quotation(self):
        self.ensure_one()
        if not self.include_planned and not self.include_done:
            raise UserError(_('Select at least one line type (planned and/or done).'))
        candidates = self.plan_id.line_ids.filtered(
            lambda l: l.state != 'billed' and l.procedure_id.product_id
        )
        lines = self.env['dental.treatment.line']
        if self.include_planned:
            lines |= candidates.filtered(lambda l: l.state == 'planned')
        if self.include_done:
            lines |= candidates.filtered(lambda l: l.state == 'done')

        if not lines:
            raise UserError(_('No billable lines with a linked product. Add products on procedures or adjust filters.'))

        order_lines = []
        for line in lines:
            product = line.procedure_id.product_id
            name = line.procedure_id.name
            if line.tooth_id:
                name = _('%s — tooth %s') % (name, line.tooth_id.code)
            elif line.tooth_fdi:
                name = _('%s — tooth %s') % (name, line.tooth_fdi)
            order_lines.append((0, 0, {
                'product_id': product.id,
                'product_uom_qty': line.quantity,
                'name': name,
            }))

        order = self.env['sale.order'].create({
            'partner_id': self.plan_id.partner_id.id,
            'order_line': order_lines,
            'origin': self.plan_id.name,
        })
        self.plan_id.write({'sale_order_id': order.id})
        lines.write({'state': 'billed'})
        return {
            'type': 'ir.actions.act_window',
            'name': _('Quotation'),
            'res_model': 'sale.order',
            'res_id': order.id,
            'view_mode': 'form',
            'target': 'current',
        }
