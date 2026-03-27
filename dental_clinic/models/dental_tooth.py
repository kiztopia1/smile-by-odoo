# -*- coding: utf-8 -*-

from odoo import api, fields, models


class DentalTooth(models.Model):
    _name = 'dental.tooth'
    _description = 'Dental Tooth (FDI notation)'
    _order = 'code'

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)

    _sql_constraints = [
        ('dental_tooth_code_unique', 'unique(code)', 'FDI tooth code must be unique.'),
    ]

    @api.model
    def _load_default_teeth(self):
        if self.search_count([]):
            return
        labels = {
            '11': 'UR Central Incisor', '12': 'UR Lateral Incisor', '13': 'UR Canine',
            '14': 'UR 1st Premolar', '15': 'UR 2nd Premolar', '16': 'UR 1st Molar',
            '17': 'UR 2nd Molar', '18': 'UR 3rd Molar',
            '21': 'UL Central Incisor', '22': 'UL Lateral Incisor', '23': 'UL Canine',
            '24': 'UL 1st Premolar', '25': 'UL 2nd Premolar', '26': 'UL 1st Molar',
            '27': 'UL 2nd Molar', '28': 'UL 3rd Molar',
            '31': 'LL Central Incisor', '32': 'LL Lateral Incisor', '33': 'LL Canine',
            '34': 'LL 1st Premolar', '35': 'LL 2nd Premolar', '36': 'LL 1st Molar',
            '37': 'LL 2nd Molar', '38': 'LL 3rd Molar',
            '41': 'LR Central Incisor', '42': 'LR Lateral Incisor', '43': 'LR Canine',
            '44': 'LR 1st Premolar', '45': 'LR 2nd Premolar', '46': 'LR 1st Molar',
            '47': 'LR 2nd Molar', '48': 'LR 3rd Molar',
        }
        self.create([{'code': c, 'name': f'{c} {labels[c]}'} for c in sorted(labels)])
