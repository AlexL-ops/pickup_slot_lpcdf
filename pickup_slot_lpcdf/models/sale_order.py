# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    pickup_slot_id = fields.Many2one(
        'pickup.slot',
        string='Créneau de retrait',
        help='Créneau choisi par le client pour venir récupérer sa commande'
    )
    pickup_slot_label = fields.Char(
        string='Créneau de retrait (texte)',
        related='pickup_slot_id.name',
        store=True
    )

    def _get_pickup_slot_display(self):
        """Retourne l'affichage du créneau pour les emails et documents"""
        if self.pickup_slot_id:
            return self.pickup_slot_id.name
        return 'Non défini'
