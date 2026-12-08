// Online Mobile Store - Main JavaScript

document.addEventListener('DOMContentLoaded', () => {
    // Enable Bootstrap tooltips if any
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map((tooltipTriggerEl) => new bootstrap.Tooltip(tooltipTriggerEl));

    // Auto dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach((alert) => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Quantity selector buttons (+ and -)
    document.querySelectorAll('.qty-btn').forEach((btn) => {
        btn.addEventListener('click', function () {
            const input = this.closest('.input-group').querySelector('.qty-input');
            if (!input) return;
            let val = parseInt(input.value) || 1;
            const max = parseInt(input.getAttribute('max')) || 999;
            const min = parseInt(input.getAttribute('min')) || 1;

            if (this.dataset.action === 'increase') {
                if (val < max) val += 1;
            } else if (this.dataset.action === 'decrease') {
                if (val > min) val -= 1;
            }
            input.value = val;
        });
    });

    // Interactive Card Number Formatter for payment simulation
    const cardInput = document.getElementById('cardNumberInput');
    if (cardInput) {
        cardInput.addEventListener('input', function (e) {
            let value = e.target.value.replace(/\D/g, '');
            let formattedValue = '';
            for (let i = 0; i < value.length; i++) {
                if (i > 0 && i % 4 === 0) formattedValue += ' ';
                formattedValue += value[i];
            }
            e.target.value = formattedValue.substring(0, 19);
            const preview = document.getElementById('cardPreviewNumber');
            if (preview) {
                preview.textContent = e.target.value || '•••• •••• •••• ••••';
            }
        });
    }

    const cardExpiry = document.getElementById('cardExpiryInput');
    if (cardExpiry) {
        cardExpiry.addEventListener('input', function (e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 2) {
                value = value.substring(0, 2) + '/' + value.substring(2, 4);
            }
            e.target.value = value.substring(0, 5);
            const preview = document.getElementById('cardPreviewExpiry');
            if (preview) {
                preview.textContent = e.target.value || 'MM/YY';
            }
        });
    }

    const cardHolder = document.getElementById('cardHolderInput');
    if (cardHolder) {
        cardHolder.addEventListener('input', function (e) {
            const preview = document.getElementById('cardPreviewHolder');
            if (preview) {
                preview.textContent = e.target.value.toUpperCase() || 'CARD HOLDER';
            }
        });
    }

    // Initialize & display all Bootstrap Toasts
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.forEach((toastEl) => {
        const toast = bootstrap.Toast.getOrCreateInstance(toastEl);
        toast.show();
    });

    // Modern Delete Confirmation Modal Interceptor
    const deleteModalEl = document.getElementById('deleteConfirmModal');
    let deleteConfirmModal = null;
    if (deleteModalEl && typeof bootstrap !== 'undefined' && bootstrap.Modal) {
        deleteConfirmModal = new bootstrap.Modal(deleteModalEl);
    }

    const deleteModalTitle = document.getElementById('deleteModalTitle');
    const deleteModalMessage = document.getElementById('deleteModalMessage');
    const deleteConfirmBtn = document.getElementById('deleteConfirmBtn');
    const deleteConfirmBtnText = document.getElementById('deleteConfirmBtnText');

    let pendingDeleteAction = null;

    document.addEventListener('click', (e) => {
        const trigger = e.target.closest('.delete-confirm-trigger');
        if (!trigger) return;

        e.preventDefault();
        e.stopPropagation();

        const itemName = trigger.getAttribute('data-item-name') || 'this item';
        const actionType = trigger.getAttribute('data-action-type') || 'delete';
        const deleteUrl = trigger.getAttribute('data-delete-url') || trigger.getAttribute('href');
        const formId = trigger.getAttribute('data-delete-form');

        let title = 'Remove Item?';
        let message = `Are you sure you want to remove <strong>${itemName}</strong>? This action will remove it from your session.`;
        let btnText = 'Yes, Remove';

        if (actionType === 'cart') {
            title = 'Remove from Cart?';
            message = `Are you sure you want to remove <strong>${itemName}</strong> from your shopping cart?`;
            btnText = 'Yes, Remove';
        } else if (actionType === 'wishlist') {
            title = 'Remove from Wishlist?';
            message = `Are you sure you want to remove <strong>${itemName}</strong> from your wishlist?`;
            btnText = 'Yes, Remove';
        } else if (actionType === 'order') {
            title = 'Cancel Order?';
            message = `Are you sure you want to cancel <strong>${itemName}</strong>? The order status will become Cancelled and reserved inventory will be restored.`;
            btnText = 'Yes, Cancel Order';
        } else if (actionType === 'product' || actionType === 'dashboard-product') {
            title = 'Delete Smartphone?';
            message = `Are you sure you want to permanently delete <strong>${itemName}</strong> from your store?`;
            btnText = 'Yes, Delete';
        } else if (actionType === 'category' || actionType === 'dashboard-category') {
            title = 'Delete Category?';
            message = `Are you sure you want to permanently delete category <strong>${itemName}</strong>?`;
            btnText = 'Yes, Delete';
        }

        if (deleteModalTitle) deleteModalTitle.textContent = title;
        if (deleteModalMessage) deleteModalMessage.innerHTML = message;
        if (deleteConfirmBtnText) deleteConfirmBtnText.textContent = btnText;

        pendingDeleteAction = () => {
            if (formId) {
                const form = document.getElementById(formId);
                if (form) {
                    form.submit();
                    return;
                }
            }
            if (deleteUrl && deleteUrl !== '#' && !deleteUrl.startsWith('javascript:')) {
                window.location.href = deleteUrl;
            }
        };

        if (deleteConfirmModal) {
            deleteConfirmModal.show();
        } else if (confirm(message.replace(/<[^>]+>/g, ''))) {
            pendingDeleteAction();
        }
    });

    if (deleteConfirmBtn) {
        deleteConfirmBtn.addEventListener('click', (e) => {
            e.preventDefault();
            deleteConfirmBtn.classList.add('disabled');
            deleteConfirmBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Removing...';
            if (pendingDeleteAction) {
                pendingDeleteAction();
            }
        });
    }

    // Preserve sidebar & brand filter scroll positions across auto-submitting filters
    const sidebarCard = document.querySelector('.sticky-sidebar-card');
    const brandFilterList = document.getElementById('brandFilterList');

    if (sidebarCard) {
        const savedCardScroll = sessionStorage.getItem('sidebar_card_scroll');
        if (savedCardScroll !== null) {
            sidebarCard.scrollTop = parseInt(savedCardScroll, 10);
        }
        sidebarCard.addEventListener('scroll', () => {
            sessionStorage.setItem('sidebar_card_scroll', sidebarCard.scrollTop);
        });
    }

    if (brandFilterList) {
        const savedBrandScroll = sessionStorage.getItem('brand_filter_scroll');
        if (savedBrandScroll !== null) {
            brandFilterList.scrollTop = parseInt(savedBrandScroll, 10);
        }
        brandFilterList.addEventListener('scroll', () => {
            sessionStorage.setItem('brand_filter_scroll', brandFilterList.scrollTop);
        });
    }

    // Reset saved scroll positions on filter reset/clear
    document.querySelectorAll('.filter-clear-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
            sessionStorage.removeItem('sidebar_card_scroll');
            sessionStorage.removeItem('brand_filter_scroll');
        });
    });
});

// Global Toast helper
window.showToast = function ({ title = 'Notification', message = '', type = 'info', delay = 5000 }) {
    const container = document.getElementById('globalToastContainer');
    if (!container) return;

    const isDelete = type === 'delete' || type === 'danger';
    const toastEl = document.createElement('div');
    toastEl.className = `toast custom-toast ${isDelete ? 'toast-delete' : (type === 'success' ? 'toast-success' : (type === 'warning' ? 'toast-warning' : 'toast-info'))} show`;
    toastEl.setAttribute('role', 'alert');
    toastEl.setAttribute('aria-live', 'assertive');
    toastEl.setAttribute('aria-atomic', 'true');
    toastEl.setAttribute('data-bs-autohide', 'true');
    toastEl.setAttribute('data-bs-delay', delay);

    const iconClass = isDelete ? 'bi-trash3-fill' : (type === 'success' ? 'bi-check-lg' : (type === 'warning' ? 'bi-exclamation-triangle-fill' : 'bi-info-lg'));
    const badgeClass = isDelete ? 'bg-delete' : (type === 'success' ? 'bg-success-toast' : (type === 'warning' ? 'bg-warning-toast' : 'bg-info-toast'));
    const textClass = isDelete ? 'text-danger' : (type === 'success' ? 'text-success' : (type === 'warning' ? 'text-warning' : 'text-primary'));

    toastEl.innerHTML = `
        <div class="toast-header">
            <span class="toast-icon-badge ${badgeClass} me-2">
                <i class="bi ${iconClass}"></i>
            </span>
            <strong class="me-auto ${textClass} fw-bold">${title}</strong>
            <small class="text-muted">Just now</small>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body d-flex align-items-center gap-2">
            ${isDelete ? '<i class="bi bi-trash3 text-danger fs-5 flex-shrink-0"></i>' : ''}
            <div>${message}</div>
        </div>
    `;

    container.appendChild(toastEl);
    const bsToast = bootstrap.Toast.getOrCreateInstance(toastEl);
    bsToast.show();

    toastEl.addEventListener('hidden.bs.toast', () => {
        toastEl.remove();
    });
};

window.showDeleteToast = function (message, title = 'Item Deleted') {
    window.showToast({ title, message, type: 'delete' });
};

// Print invoice function
function printInvoice() {
    window.print();
}
