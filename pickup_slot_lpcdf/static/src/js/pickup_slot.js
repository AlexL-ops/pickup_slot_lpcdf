/** @odoo-module **/

import { jsonrpc } from "@web/core/network/rpc_service";

document.addEventListener('DOMContentLoaded', function () {

    const slotSection = document.getElementById('pickup_slot_section');
    if (!slotSection) return;

    const loading = document.getElementById('lpcdf_loading');
    const slotsContainer = document.getElementById('lpcdf_slots_container');
    const noSlots = document.getElementById('lpcdf_no_slots');
    const daysList = document.getElementById('lpcdf_days_list');
    const hoursSection = document.getElementById('lpcdf_hours_section');
    const hoursList = document.getElementById('lpcdf_hours_list');
    const selectedSlotDiv = document.getElementById('lpcdf_selected_slot');
    const selectedSlotText = document.getElementById('lpcdf_selected_slot_text');
    const errorDiv = document.getElementById('lpcdf_error');
    const errorText = document.getElementById('lpcdf_error_text');

    let allSlots = {};
    let selectedDay = null;
    let selectedSlotId = null;

    // Charger les créneaux disponibles
    fetch('/shop/pickup-slots', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ jsonrpc: '2.0', method: 'call', params: {} })
    })
    .then(response => response.json())
    .then(data => {
        loading.style.display = 'none';

        if (!data.result || !data.result.success) {
            noSlots.style.display = 'block';
            return;
        }

        allSlots = data.result.slots_by_date;
        const days = Object.keys(allSlots);

        if (days.length === 0) {
            noSlots.style.display = 'block';
            return;
        }

        slotsContainer.style.display = 'block';
        renderDays(days);
    })
    .catch(err => {
        loading.style.display = 'none';
        noSlots.style.display = 'block';
        console.error('Erreur chargement créneaux:', err);
    });

    // Afficher les jours disponibles
    function renderDays(days) {
        daysList.innerHTML = '';
        days.forEach(day => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'btn btn-outline-danger lpcdf-day-btn';
            btn.textContent = day;
            btn.dataset.day = day;
            btn.addEventListener('click', () => selectDay(day, btn));
            daysList.appendChild(btn);
        });
    }

    // Sélectionner un jour
    function selectDay(day, btn) {
        // Reset sélection
        document.querySelectorAll('.lpcdf-day-btn').forEach(b => {
            b.classList.remove('active', 'btn-danger');
            b.classList.add('btn-outline-danger');
        });

        btn.classList.remove('btn-outline-danger');
        btn.classList.add('active', 'btn-danger');

        selectedDay = day;
        selectedSlotId = null;
        selectedSlotDiv.style.display = 'none';

        renderHours(allSlots[day]);
        hoursSection.style.display = 'block';
    }

    // Afficher les heures du jour sélectionné
    function renderHours(slots) {
        hoursList.innerHTML = '';
        slots.forEach(slot => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'btn btn-outline-secondary lpcdf-hour-btn';
            btn.dataset.slotId = slot.id;
            btn.dataset.slotName = slot.name;

            const remaining = slot.remaining;
            btn.innerHTML = `
                <span class="slot-time">${slot.label}</span>
                <small class="d-block text-muted">${remaining} place${remaining > 1 ? 's' : ''}</small>
            `;

            if (remaining <= 0) {
                btn.disabled = true;
                btn.classList.add('disabled');
                btn.innerHTML += '<small class="d-block text-danger">Complet</small>';
            }

            btn.addEventListener('click', () => selectSlot(slot, btn));
            hoursList.appendChild(btn);
        });
    }

    // Sélectionner un créneau horaire
    function selectSlot(slot, btn) {
        document.querySelectorAll('.lpcdf-hour-btn').forEach(b => {
            b.classList.remove('active', 'btn-danger');
            b.classList.add('btn-outline-secondary');
        });

        btn.classList.remove('btn-outline-secondary');
        btn.classList.add('active', 'btn-danger');

        selectedSlotId = slot.id;
        errorDiv.style.display = 'none';

        // Envoyer le créneau choisi au serveur
        fetch('/shop/set-pickup-slot', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                jsonrpc: '2.0',
                method: 'call',
                params: { slot_id: slot.id }
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.result && data.result.success) {
                selectedSlotText.textContent = ` ${slot.name}`;
                selectedSlotDiv.style.display = 'block';
            } else {
                const msg = data.result ? data.result.error : 'Erreur lors de la réservation';
                errorText.textContent = msg;
                errorDiv.style.display = 'block';
                selectedSlotDiv.style.display = 'none';
            }
        })
        .catch(() => {
            errorText.textContent = 'Une erreur est survenue. Veuillez réessayer.';
            errorDiv.style.display = 'block';
        });
    }

    // Bloquer la validation du checkout si aucun créneau sélectionné
    const checkoutForm = document.querySelector('form[name="o_website_sale_checkout"]');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function (e) {
            if (!selectedSlotId) {
                e.preventDefault();
                e.stopPropagation();
                errorText.textContent = '⚠️ Veuillez choisir un créneau de retrait avant de continuer.';
                errorDiv.style.display = 'block';
                slotSection.scrollIntoView({ behavior: 'smooth' });
            }
        });
    }
});
