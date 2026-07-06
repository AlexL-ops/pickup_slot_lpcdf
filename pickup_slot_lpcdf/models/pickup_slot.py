# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import datetime, timedelta
import pytz

# Jours ouverts et horaires
HORAIRES = {
    1: {'label': 'Mardi',    'debut': '08:30', 'fin': '20:00'},  # 1 = Mardi
    2: {'label': 'Mercredi', 'debut': '08:30', 'fin': '20:00'},  # 2 = Mercredi
    3: {'label': 'Jeudi',    'debut': '08:30', 'fin': '20:00'},  # 3 = Jeudi
    4: {'label': 'Vendredi', 'debut': '08:30', 'fin': '20:00'},  # 4 = Vendredi
    5: {'label': 'Samedi',   'debut': '08:30', 'fin': '20:00'},  # 5 = Samedi
    6: {'label': 'Dimanche', 'debut': '08:30', 'fin': '13:00'},  # 6 = Dimanche
}

# Créneaux commandes : 10h à 18h toutes les 30 min
SLOT_START = 10   # 10h00
SLOT_END   = 18   # 18h00 (dernier créneau 17h30)
SLOT_INTERVAL = 30  # minutes
MAX_ORDERS_PER_SLOT = 10
MIN_DELAY_HOURS = 2  # délai minimum 2h


class PickupSlot(models.Model):
    _name = 'pickup.slot'
    _description = 'Créneau de Retrait en Magasin'
    _order = 'datetime_start asc'

    name = fields.Char(
        string='Créneau',
        compute='_compute_name',
        store=True
    )
    datetime_start = fields.Datetime(
        string='Début du créneau',
        required=True
    )
    datetime_end = fields.Datetime(
        string='Fin du créneau',
        required=True
    )
    order_ids = fields.One2many(
        'sale.order',
        'pickup_slot_id',
        string='Commandes'
    )
    order_count = fields.Integer(
        string='Nombre de commandes',
        compute='_compute_order_count',
        store=True
    )
    is_full = fields.Boolean(
        string='Complet',
        compute='_compute_is_full',
        store=True
    )
    max_orders = fields.Integer(
        string='Maximum de commandes',
        default=MAX_ORDERS_PER_SLOT
    )

    @api.depends('datetime_start')
    def _compute_name(self):
        JOURS = {
            0: 'Lundi', 1: 'Mardi', 2: 'Mercredi',
            3: 'Jeudi', 4: 'Vendredi', 5: 'Samedi', 6: 'Dimanche'
        }
        for slot in self:
            if slot.datetime_start:
                dt = fields.Datetime.context_timestamp(slot, slot.datetime_start)
                jour = JOURS.get(dt.weekday(), '')
                slot.name = f"{jour} {dt.strftime('%d/%m/%Y')} à {dt.strftime('%H:%M')}"
            else:
                slot.name = 'Créneau'

    @api.depends('order_ids')
    def _compute_order_count(self):
        for slot in self:
            slot.order_count = len(slot.order_ids)

    @api.depends('order_count', 'max_orders')
    def _compute_is_full(self):
        for slot in self:
            slot.is_full = slot.order_count >= slot.max_orders

    @api.model
    def get_available_slots(self):
        """
        Retourne les créneaux disponibles pour les 7 prochains jours.
        Délai minimum : 2h après l'heure de commande.
        Créneaux : 10h à 18h toutes les 30 min.
        Jours ouverts : Mardi(1) à Samedi(5) + Dimanche(6).
        """
        tz = pytz.timezone('Africa/Tunis')
        now = datetime.now(tz)
        min_pickup_time = now + timedelta(hours=MIN_DELAY_HOURS)

        slots = []
        # Générer les créneaux pour les 14 prochains jours
        for day_offset in range(0, 14):
            day = now + timedelta(days=day_offset)
            weekday = day.weekday()  # 0=Lundi, 1=Mardi...

            # Vérifier si ce jour est ouvert (1=Mardi à 5=Samedi, 6=Dimanche)
            if weekday not in HORAIRES:
                continue

            # Générer les créneaux de 10h à 18h toutes les 30min
            current_slot = day.replace(
                hour=SLOT_START, minute=0, second=0, microsecond=0
            )
            end_time = day.replace(
                hour=SLOT_END, minute=0, second=0, microsecond=0
            )

            while current_slot < end_time:
                # Vérifier délai minimum 2h
                if current_slot > min_pickup_time:
                    slot_end = current_slot + timedelta(minutes=SLOT_INTERVAL)

                    # Chercher ou créer le créneau en base
                    slot_utc_start = current_slot.astimezone(pytz.utc).replace(tzinfo=None)
                    slot_utc_end = slot_end.astimezone(pytz.utc).replace(tzinfo=None)

                    existing = self.search([
                        ('datetime_start', '=', slot_utc_start)
                    ], limit=1)

                    if existing:
                        if not existing.is_full:
                            slots.append({
                                'id': existing.id,
                                'name': existing.name,
                                'datetime': current_slot.strftime('%Y-%m-%d %H:%M'),
                                'label': current_slot.strftime('%H:%M'),
                                'date_label': self._get_date_label(current_slot),
                                'remaining': existing.max_orders - existing.order_count,
                            })
                    else:
                        # Créer le créneau
                        new_slot = self.create({
                            'datetime_start': slot_utc_start,
                            'datetime_end': slot_utc_end,
                            'max_orders': MAX_ORDERS_PER_SLOT,
                        })
                        slots.append({
                            'id': new_slot.id,
                            'name': new_slot.name,
                            'datetime': current_slot.strftime('%Y-%m-%d %H:%M'),
                            'label': current_slot.strftime('%H:%M'),
                            'date_label': self._get_date_label(current_slot),
                            'remaining': MAX_ORDERS_PER_SLOT,
                        })

                current_slot += timedelta(minutes=SLOT_INTERVAL)

            # Arrêter après avoir trouvé 7 jours avec des créneaux
            if len([s for s in slots if s['date_label']]) >= 7 * 16:
                break

        return slots

    def _get_date_label(self, dt):
        JOURS = {
            0: 'Lundi', 1: 'Mardi', 2: 'Mercredi',
            3: 'Jeudi', 4: 'Vendredi', 5: 'Samedi', 6: 'Dimanche'
        }
        MOIS = {
            1: 'janvier', 2: 'février', 3: 'mars', 4: 'avril',
            5: 'mai', 6: 'juin', 7: 'juillet', 8: 'août',
            9: 'septembre', 10: 'octobre', 11: 'novembre', 12: 'décembre'
        }
        return f"{JOURS[dt.weekday()]} {dt.day} {MOIS[dt.month]}"
