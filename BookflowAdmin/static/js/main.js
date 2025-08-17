/**
 * Main JavaScript file for Bookstore Fulfillment System
 * Provides common functionality and utilities across all pages
 */

$(document).ready(function() {
    // Initialize common components
    initializeTooltips();
    initializePopovers();
    initializeAlerts();
    initializeFormValidation();
    initializeDataTables();
    initializeConfirmDialogs();
    
    // Auto-hide success messages after 5 seconds
    setTimeout(function() {
        $('.alert-success').fadeOut('slow');
    }, 5000);
    
    // Initialize loading states for forms
    initializeLoadingStates();
    
    // Initialize keyboard shortcuts
    initializeKeyboardShortcuts();
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize Bootstrap popovers
 */
function initializePopovers() {
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

/**
 * Initialize alert functionality
 */
function initializeAlerts() {
    // Make alerts auto-dismissible
    $('.alert').each(function() {
        if (!$(this).find('.btn-close').length && !$(this).hasClass('alert-permanent')) {
            $(this).append('<button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>');
        }
    });
}

/**
 * Initialize form validation
 */
function initializeFormValidation() {
    // Add Bootstrap validation classes
    $('form').on('submit', function(e) {
        var form = this;
        if (form.checkValidity() === false) {
            e.preventDefault();
            e.stopPropagation();
        }
        $(form).addClass('was-validated');
    });
    
    // Real-time validation for required fields
    $('input[required], select[required], textarea[required]').on('blur', function() {
        if ($(this).val().trim() === '') {
            $(this).addClass('is-invalid');
        } else {
            $(this).removeClass('is-invalid').addClass('is-valid');
        }
    });
    
    // Email validation
    $('input[type="email"]').on('blur', function() {
        var email = $(this).val();
        var emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (email && !emailRegex.test(email)) {
            $(this).addClass('is-invalid');
            if (!$(this).siblings('.invalid-feedback').length) {
                $(this).after('<div class="invalid-feedback">Please enter a valid email address.</div>');
            }
        } else if (email) {
            $(this).removeClass('is-invalid').addClass('is-valid');
        }
    });
    
    // Phone number formatting
    $('input[type="tel"], input[name*="phone"]').on('input', function() {
        var value = $(this).val().replace(/\D/g, '');
        if (value.length >= 6) {
            value = value.replace(/(\d{3})(\d{3})(\d{4})/, '($1) $2-$3');
        }
        $(this).val(value);
    });
}

/**
 * Initialize DataTables with common settings
 */
function initializeDataTables() {
    // Common DataTable settings
    var defaultSettings = {
        "pageLength": 25,
        "responsive": true,
        "stateSave": true,
        "language": {
            "search": "Search:",
            "lengthMenu": "Show _MENU_ entries",
            "info": "Showing _START_ to _END_ of _TOTAL_ entries",
            "infoEmpty": "No entries available",
            "infoFiltered": "(filtered from _MAX_ total entries)",
            "paginate": {
                "first": "First",
                "last": "Last",
                "next": "Next",
                "previous": "Previous"
            },
            "emptyTable": "No data available in table"
        },
        "dom": '<"row"<"col-sm-12 col-md-6"l><"col-sm-12 col-md-6"f>>' +
               '<"row"<"col-sm-12"tr>>' +
               '<"row"<"col-sm-12 col-md-5"i><"col-sm-12 col-md-7"p>>',
        "columnDefs": [
            {
                "targets": 'no-sort',
                "orderable": false
            }
        ]
    };
    
    // Apply to tables that don't have DataTable already initialized
    $('table.data-table:not(.dataTable)').each(function() {
        $(this).DataTable(defaultSettings);
    });
}

/**
 * Initialize confirmation dialogs for dangerous actions
 */
function initializeConfirmDialogs() {
    // Confirm delete actions
    $('[data-confirm-delete]').on('click', function(e) {
        e.preventDefault();
        var message = $(this).data('confirm-delete') || 'Are you sure you want to delete this item? This action cannot be undone.';
        if (confirm(message)) {
            if ($(this).is('form')) {
                $(this).submit();
            } else if ($(this).attr('href')) {
                window.location.href = $(this).attr('href');
            } else if ($(this).is('button') && $(this).closest('form').length) {
                $(this).closest('form').submit();
            }
        }
    });
    
    // Confirm other actions
    $('[data-confirm]').on('click', function(e) {
        e.preventDefault();
        var message = $(this).data('confirm') || 'Are you sure you want to perform this action?';
        if (confirm(message)) {
            if ($(this).is('form')) {
                $(this).submit();
            } else if ($(this).attr('href')) {
                window.location.href = $(this).attr('href');
            } else if ($(this).is('button') && $(this).closest('form').length) {
                $(this).closest('form').submit();
            }
        }
    });
}

/**
 * Initialize loading states for forms and buttons
 */
function initializeLoadingStates() {
    // Show loading state on form submission
    $('form').on('submit', function() {
        var $submitBtn = $(this).find('button[type="submit"], input[type="submit"]');
        var originalText = $submitBtn.html() || $submitBtn.val();
        
        $submitBtn.prop('disabled', true);
        if ($submitBtn.is('button')) {
            $submitBtn.html('<i class="fas fa-spinner fa-spin"></i> Processing...');
        } else {
            $submitBtn.val('Processing...');
        }
        
        // Store original text for potential restoration
        $submitBtn.data('original-text', originalText);
    });
    
    // Loading state for AJAX buttons
    $('.btn-ajax').on('click', function() {
        var $btn = $(this);
        var originalText = $btn.html();
        
        $btn.prop('disabled', true)
            .html('<i class="fas fa-spinner fa-spin"></i> Loading...')
            .data('original-text', originalText);
    });
}

/**
 * Initialize keyboard shortcuts
 */
function initializeKeyboardShortcuts() {
    $(document).on('keydown', function(e) {
        // Ctrl/Cmd + S to save forms
        if ((e.ctrlKey || e.metaKey) && e.key === 's') {
            e.preventDefault();
            var $form = $('form:visible').first();
            if ($form.length) {
                $form.submit();
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            $('.modal.show').modal('hide');
        }
        
        // Ctrl/Cmd + / to focus search
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            var $searchInput = $('input[name="search"], input[type="search"]').first();
            if ($searchInput.length) {
                $searchInput.focus();
            }
        }
    });
}

/**
 * Utility function to format currency
 */
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

/**
 * Utility function to format dates
 */
function formatDate(date, options = {}) {
    const defaultOptions = {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    };
    const formatOptions = { ...defaultOptions, ...options };
    
    if (typeof date === 'string') {
        date = new Date(date);
    }
    
    return date.toLocaleDateString('en-US', formatOptions);
}

/**
 * Utility function to show toast notifications
 */
function showToast(message, type = 'info', duration = 5000) {
    var toastClass = 'alert-' + type;
    var iconClass = {
        'success': 'fas fa-check-circle',
        'error': 'fas fa-exclamation-circle',
        'warning': 'fas fa-exclamation-triangle',
        'info': 'fas fa-info-circle'
    }[type] || 'fas fa-info-circle';
    
    var toastHtml = `
        <div class="alert ${toastClass} alert-dismissible fade show position-fixed" 
             style="top: 20px; right: 20px; z-index: 9999; min-width: 300px;" role="alert">
            <i class="${iconClass}"></i> ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    `;
    
    $('body').append(toastHtml);
    
    // Auto remove after duration
    setTimeout(function() {
        $('.alert').last().fadeOut('slow', function() {
            $(this).remove();
        });
    }, duration);
}

/**
 * Utility function to debounce function calls
 */
function debounce(func, wait, immediate) {
    var timeout;
    return function() {
        var context = this, args = arguments;
        var later = function() {
            timeout = null;
            if (!immediate) func.apply(context, args);
        };
        var callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        if (callNow) func.apply(context, args);
    };
}

/**
 * Utility function to validate forms
 */
function validateForm(formSelector) {
    var isValid = true;
    var $form = $(formSelector);
    
    $form.find('input[required], select[required], textarea[required]').each(function() {
        if (!$(this).val().trim()) {
            $(this).addClass('is-invalid');
            isValid = false;
        } else {
            $(this).removeClass('is-invalid');
        }
    });
    
    return isValid;
}

/**
 * Utility function to reset form validation states
 */
function resetFormValidation(formSelector) {
    var $form = $(formSelector);
    $form.removeClass('was-validated');
    $form.find('.is-invalid, .is-valid').removeClass('is-invalid is-valid');
    $form.find('.invalid-feedback').remove();
}

/**
 * Utility function to serialize form data as JSON
 */
function serializeFormJSON(formSelector) {
    var $form = $(formSelector);
    var formData = {};
    
    $form.serializeArray().forEach(function(field) {
        if (formData[field.name]) {
            if (!Array.isArray(formData[field.name])) {
                formData[field.name] = [formData[field.name]];
            }
            formData[field.name].push(field.value);
        } else {
            formData[field.name] = field.value;
        }
    });
    
    return formData;
}

/**
 * Utility function to update URL parameters without reload
 */
function updateURLParameter(param, value) {
    var url = new URL(window.location);
    if (value) {
        url.searchParams.set(param, value);
    } else {
        url.searchParams.delete(param);
    }
    window.history.replaceState({}, '', url);
}

/**
 * Utility function to get URL parameter
 */
function getURLParameter(param) {
    var url = new URL(window.location);
    return url.searchParams.get(param);
}

/**
 * Utility function to copy text to clipboard
 */
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function() {
            showToast('Copied to clipboard!', 'success', 2000);
        });
    } else {
        // Fallback for older browsers
        var textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {
            document.execCommand('copy');
            showToast('Copied to clipboard!', 'success', 2000);
        } catch (err) {
            showToast('Failed to copy to clipboard', 'error', 3000);
        }
        document.body.removeChild(textArea);
    }
}

/**
 * Utility function to print specific element
 */
function printElement(elementSelector) {
    var $element = $(elementSelector);
    if (!$element.length) return;
    
    var printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <html>
        <head>
            <title>Print</title>
            <link href="https://cdn.replit.com/agent/bootstrap-agent-dark-theme.min.css" rel="stylesheet">
            <style>
                body { margin: 0; padding: 20px; }
                @media print { body { margin: 0; padding: 0; } }
            </style>
        </head>
        <body>
            ${$element.html()}
        </body>
        </html>
    `);
    
    printWindow.document.close();
    printWindow.focus();
    
    setTimeout(function() {
        printWindow.print();
        printWindow.close();
    }, 250);
}

/**
 * Initialize file upload drag and drop
 */
function initializeFileUpload(selector) {
    $(selector).on('dragover dragenter', function(e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).addClass('border-primary bg-light');
    });
    
    $(selector).on('dragleave dragend drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).removeClass('border-primary bg-light');
    });
    
    $(selector).on('drop', function(e) {
        var files = e.originalEvent.dataTransfer.files;
        if (files.length > 0) {
            $(this).find('input[type="file"]')[0].files = files;
            showToast(`${files.length} file(s) selected`, 'success', 2000);
        }
    });
}

/**
 * Auto-save functionality for forms
 */
function enableAutoSave(formSelector, saveCallback, interval = 30000) {
    var $form = $(formSelector);
    var savedData = serializeFormJSON(formSelector);
    var saveTimer;
    
    $form.on('input change', function() {
        clearTimeout(saveTimer);
        saveTimer = setTimeout(function() {
            var currentData = serializeFormJSON(formSelector);
            if (JSON.stringify(currentData) !== JSON.stringify(savedData)) {
                if (typeof saveCallback === 'function') {
                    saveCallback(currentData);
                    savedData = currentData;
                    showToast('Auto-saved', 'info', 2000);
                }
            }
        }, interval);
    });
}

/**
 * Initialize sticky elements
 */
function initializeStickyElements() {
    $('.sticky-top').each(function() {
        var $element = $(this);
        var originalOffset = $element.offset().top;
        
        $(window).scroll(function() {
            if ($(window).scrollTop() > originalOffset) {
                $element.addClass('stuck');
            } else {
                $element.removeClass('stuck');
            }
        });
    });
}

// Global error handler for AJAX requests
$(document).ajaxError(function(event, jqXHR, ajaxSettings, thrownError) {
    console.error('AJAX Error:', thrownError);
    showToast('An error occurred while processing your request. Please try again.', 'error');
    
    // Re-enable any disabled buttons
    $('.btn[disabled]').prop('disabled', false);
    $('.btn').each(function() {
        var originalText = $(this).data('original-text');
        if (originalText) {
            $(this).html(originalText);
        }
    });
});

// Global success handler for AJAX requests
$(document).ajaxSuccess(function(event, xhr, settings) {
    // Re-enable any disabled buttons
    setTimeout(function() {
        $('.btn[disabled]').prop('disabled', false);
        $('.btn').each(function() {
            var originalText = $(this).data('original-text');
            if (originalText) {
                $(this).html(originalText);
            }
        });
    }, 1000);
});

// Expose utility functions globally
window.BookstoreFulfillment = {
    showToast: showToast,
    formatCurrency: formatCurrency,
    formatDate: formatDate,
    validateForm: validateForm,
    resetFormValidation: resetFormValidation,
    copyToClipboard: copyToClipboard,
    printElement: printElement,
    updateURLParameter: updateURLParameter,
    getURLParameter: getURLParameter,
    serializeFormJSON: serializeFormJSON,
    debounce: debounce,
    initializeFileUpload: initializeFileUpload,
    enableAutoSave: enableAutoSave
};
