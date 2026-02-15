// Custom JavaScript for RFQ Smart Merge System

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    initAutoHideAlerts();
    
    // Initialize tooltips
    initTooltips();
    
    // Add confirmation dialogs
    initConfirmDialogs();
    
    // Initialize form validations
    initFormValidations();
    
    // Add print functionality
    initPrintButtons();
});

/**
 * Auto-hide alerts after 5 seconds
 */
function initAutoHideAlerts() {
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * Initialize Bootstrap tooltips
 */
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Add confirmation dialogs for delete actions
 */
function initConfirmDialogs() {
    const deleteForms = document.querySelectorAll('form[onsubmit*="confirm"]');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const message = this.getAttribute('onsubmit').match(/'([^']+)'/)[1];
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
}

/**
 * Initialize form validations and submission handling
 */
function initFormValidations() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            // Check validity
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
                form.classList.add('was-validated');
                return false;
            }
            
            // Add loading indicator to submit button
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="loading"></span> Processing...';
                
                // Auto-restore after 5 seconds in case of issues
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 5000);
            }
            
            form.classList.add('was-validated');
        });
    });
}

/**
 * Add print functionality for merged RFQ
 */
function initPrintButtons() {
    // Create print button if on merged RFQ page
    if (window.location.pathname.includes('view_merged_rfq')) {
        const cardHeader = document.querySelector('.card-header.bg-success');
        if (cardHeader) {
            const printBtn = document.createElement('button');
            printBtn.className = 'btn btn-light btn-sm float-end';
            printBtn.innerHTML = '<i class="bi bi-printer"></i> Print';
            printBtn.onclick = function() { window.print(); };
            cardHeader.querySelector('h4').appendChild(printBtn);
        }
    }
}

/**
 * Calculate total price dynamically
 */
function calculateTotal(quantityInput, priceInput, totalDisplay) {
    const quantity = parseFloat(quantityInput.value) || 0;
    const price = parseFloat(priceInput.value) || 0;
    const total = quantity * price;
    if (totalDisplay) {
        totalDisplay.textContent = '$' + total.toFixed(2);
    }
    return total;
}

/**
 * Format currency values
 */
function formatCurrency(value) {
    return '$' + parseFloat(value).toFixed(2);
}

/**
 * Validate numeric input
 */
function validateNumericInput(input) {
    input.addEventListener('input', function() {
        this.value = this.value.replace(/[^0-9.]/g, '');
        // Prevent multiple decimal points
        const parts = this.value.split('.');
        if (parts.length > 2) {
            this.value = parts[0] + '.' + parts.slice(1).join('');
        }
    });
}

/**
 * Initialize all numeric inputs
 */
document.querySelectorAll('input[type="number"]').forEach(input => {
    validateNumericInput(input);
});

/**
 * Search functionality enhancement
 */
const searchInput = document.querySelector('input[name="query"]');
if (searchInput) {
    searchInput.addEventListener('keyup', function(e) {
        if (e.key === 'Enter') {
            this.closest('form').submit();
        }
    });
}

/**
 * Real-time search filter for tables (optional enhancement)
 */
function filterTable(searchTerm, tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const rows = table.querySelectorAll('tbody tr');
    const term = searchTerm.toLowerCase();
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(term) ? '' : 'none';
    });
}

/**
 * Highlight edited fields
 */
function highlightEditedField(input) {
    input.style.backgroundColor = '#fff3cd';
    setTimeout(() => {
        input.style.backgroundColor = '';
    }, 2000);
}

/**
 * Copy to clipboard functionality
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Copied to clipboard!', 'success');
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}

/**
 * Show notification toast
 */
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 80px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

/**
 * Format job card number input
 */
const jobCardInput = document.getElementById('job_card_number');
if (jobCardInput) {
    jobCardInput.addEventListener('blur', function() {
        let value = this.value.trim();
        // Auto-add # if missing
        if (value && !value.startsWith('#')) {
            this.value = '#' + value;
        }
    });
}

/**
 * Quantity input helper (detect if it's liquid measurement)
 */
document.querySelectorAll('input[name="quantity"]').forEach(input => {
    input.addEventListener('blur', function() {
        const value = this.value.trim().toUpperCase();
        // If it contains L but not properly formatted, fix it
        if (value.match(/\d+L$/i)) {
            this.value = value.replace(/L$/i, 'L');
        }
    });
});

/**
 * Table row click to expand (for mobile responsiveness)
 */
function makeTableRowsClickable() {
    const rows = document.querySelectorAll('.table tbody tr');
    rows.forEach(row => {
        row.style.cursor = 'pointer';
        row.addEventListener('click', function(e) {
            // Don't trigger if clicking on a button or form element
            if (e.target.tagName === 'BUTTON' || e.target.tagName === 'INPUT' || 
                e.target.closest('button') || e.target.closest('form')) {
                return;
            }
            
            // Add visual feedback
            this.classList.add('table-active');
            setTimeout(() => {
                this.classList.remove('table-active');
            }, 300);
        });
    });
}

makeTableRowsClickable();

/**
 * Smooth scroll to top
 */
function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// Add scroll to top button if page is long
if (document.body.scrollHeight > 1000) {
    const scrollBtn = document.createElement('button');
    scrollBtn.className = 'btn btn-primary position-fixed';
    scrollBtn.style.cssText = 'bottom: 20px; right: 20px; z-index: 999; display: none; border-radius: 50%; width: 50px; height: 50px;';
    scrollBtn.innerHTML = '<i class="bi bi-arrow-up"></i>';
    scrollBtn.onclick = scrollToTop;
    document.body.appendChild(scrollBtn);
    
    window.addEventListener('scroll', function() {
        scrollBtn.style.display = window.scrollY > 300 ? 'block' : 'none';
    });
}

console.log('RFQ Smart Merge System - Ready');
