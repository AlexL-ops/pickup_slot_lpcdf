# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import json


class PickupSlotController(http.Controller):

    @http.route('/shop/pickup-slots', type='json', auth='public', website=True)
    def get_pickup_slots(self):
        """Retourne les créneaux disponibles en JSON pour le frontend"""
        slots = request.env['pickup.slot'].sudo().get_available_slots()

        # Regrouper par date pour l'affichage
        slots_by_date = {}
        for slot in slots:
            date_label = slot['date_label']
            if date_label not in slots_by_date:
                slots_by_date[date_label] = []
            slots_by_date[date_label].append(slot)

        return {
            'success': True,
            'slots': slots,
            'slots_by_date': slots_by_date,
        }

    @http.route('/shop/set-pickup-slot', type='json', auth='public', website=True)
    def set_pickup_slot(self, slot_id):
        """Associe le créneau choisi à la commande en cours"""
        order = request.website.sale_get_order()
        if not order:
            return {'success': False, 'error': 'Aucune commande en cours'}

        slot = request.env['pickup.slot'].sudo().browse(int(slot_id))
        if not slot.exists():
            return {'success': False, 'error': 'Créneau introuvable'}

        if slot.is_full:
            return {'success': False, 'error': 'Ce créneau est complet'}

        order.sudo().write({'pickup_slot_id': slot.id})

        return {
            'success': True,
            'slot_name': slot.name,
            'message': f'Créneau réservé : {slot.name}'
        }

    @http.route('/shop/confirm-pickup-slot', type='http', auth='public', website=True)
    def confirm_pickup_slot(self, slot_id=None, **kwargs):
        """Page de confirmation du créneau"""
        order = request.website.sale_get_order()
        if slot_id and order:
            slot = request.env['pickup.slot'].sudo().browse(int(slot_id))
            if slot.exists() and not slot.is_full:
                order.sudo().write({'pickup_slot_id': slot.id})

        return request.redirect('/shop/checkout')
