# -*- coding: utf-8 -*-

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_dental_patient = fields.Boolean(string='Dental patient')
    dental_date_of_birth = fields.Date(string='Date of birth (dental)')
    dental_insurance_ref = fields.Char(string='Insurance reference')
    dental_allergies = fields.Text(string='Allergies / medical notes')
    dental_emergency_contact = fields.Char(string='Emergency contact')
    dental_consent_signed = fields.Boolean(string='Treatment consent on file')
    dental_consent_date = fields.Date(string='Consent date')
