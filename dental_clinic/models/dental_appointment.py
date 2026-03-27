# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class DentalAppointment(models.Model):
    _name = 'dental.appointment'
    _description = 'Dental appointment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'start desc, id desc'

    name = fields.Char(required=True, default='New', copy=False)
    patient_id = fields.Many2one(
        'res.partner',
        string='Patient',
        required=True,
        ondelete='restrict',
        tracking=True,
        domain=[('is_company', '=', False)],
    )
    dentist_id = fields.Many2one(
        'hr.employee',
        string='Dentist / hygienist',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    operatory_id = fields.Many2one(
        'dental.operatory',
        string='Operatory',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    start = fields.Datetime(required=True, tracking=True)
    stop = fields.Datetime(required=True, tracking=True)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('done', 'Done'),
            ('no_show', 'No-show'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        required=True,
        tracking=True,
    )
    calendar_event_id = fields.Many2one(
        'calendar.event',
        string='Calendar event',
        copy=False,
        ondelete='set null',
    )
    company_id = fields.Many2one(
        'res.company',
        required=True,
        default=lambda self: self.env.company,
    )
    notes = fields.Html()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('dental.appointment') or 'New'
        records = super().create(vals_list)
        records._sync_calendar_event()
        return records

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get('skip_dental_calendar_sync'):
            return res
        sync_fields = {'name', 'start', 'stop', 'patient_id', 'dentist_id', 'state', 'notes'}
        if sync_fields & vals.keys():
            self._sync_calendar_event()
        return res

    def unlink(self):
        events = self.calendar_event_id
        res = super().unlink()
        events.exists().sudo().unlink()
        return res

    def _sync_calendar_event(self):
        CalendarEvent = self.env['calendar.event'].sudo()
        for appt in self:
            if appt.state in ('cancelled', 'no_show'):
                if appt.calendar_event_id:
                    cal = appt.calendar_event_id
                    appt.with_context(skip_dental_calendar_sync=True).sudo().write({'calendar_event_id': False})
                    cal.unlink()
                continue
            partner = appt.patient_id
            user = appt.dentist_id.user_id or self.env.user
            vals = {
                'name': appt.name,
                'start': appt.start,
                'stop': appt.stop,
                'user_id': user.id,
                'partner_ids': [(6, 0, partner.ids)],
                'description': appt.notes,
            }
            if appt.calendar_event_id:
                appt.calendar_event_id.sudo().write(vals)
            else:
                event = CalendarEvent.create(vals)
                appt.with_context(skip_dental_calendar_sync=True).sudo().write({'calendar_event_id': event.id})

    @api.constrains('start', 'stop')
    def _check_stop_after_start(self):
        for appt in self:
            if appt.stop <= appt.start:
                raise ValidationError(_('End time must be after start time.'))

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_no_show(self):
        self.write({'state': 'no_show'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    @api.constrains('operatory_id', 'start', 'stop', 'state')
    def _check_operatory_overlap(self):
        for appt in self:
            if appt.state in ('cancelled', 'no_show'):
                continue
            overlap = self.search_count([
                ('id', '!=', appt.id),
                ('operatory_id', '=', appt.operatory_id.id),
                ('state', 'not in', ('cancelled', 'no_show')),
                ('start', '<', appt.stop),
                ('stop', '>', appt.start),
            ])
            if overlap:
                raise ValidationError(
                    _('Another appointment is already booked in this operatory for that time.')
                )
