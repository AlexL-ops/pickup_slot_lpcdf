# -*- coding: utf-8 -*-
{
    'name': 'Créneaux de Retrait - Le Petit Coin de France',
    'version': '1.0.0',
    'category': 'eCommerce',
    'summary': 'Permet aux clients de choisir un créneau horaire de retrait en magasin',
    'description': """
        Module personnalisé pour Le Petit Coin de France.
        - Créneaux de retrait toutes les 30 minutes de 10h à 18h
        - Jours ouverts : Mardi au Samedi 8h30-20h, Dimanche 8h30-13h
        - Délai minimum de 2h entre la commande et le retrait
        - Maximum 10 commandes par créneau
    """,
    'author': 'Le Petit Coin de France',
    'depends': ['website_sale', 'sale_management'],
    'data': [
        'security/ir.model.access.csv',
        'views/pickup_slot_views.xml',
        'views/website_sale_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'pickup_slot_lpcdf/static/src/js/pickup_slot.js',
            'pickup_slot_lpcdf/static/src/css/pickup_slot.css',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
