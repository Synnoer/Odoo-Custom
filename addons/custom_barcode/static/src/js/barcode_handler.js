/**
 * custom_barcode — USB / Keyboard Barcode Scanner Handler
 *
 * USB barcode readers emulate a keyboard: they fire a rapid sequence of
 * keydown events and terminate with an Enter key. This script detects that
 * pattern globally and, when the barcode scan wizard is open, auto-submits
 * the scan without the user needing to press Enter manually.
 *
 * How it works:
 *  1. Listen for keydown on the document.
 *  2. Accumulate characters that arrive within BARCODE_TIMEOUT ms of each other.
 *  3. On Enter (or when the buffer is long enough): treat accumulated string as barcode.
 *  4. If the wizard barcode input field is present, set its value and click Scan.
 *  5. Otherwise, focus the wizard input so the next scan hits it directly.
 *
 * Compatible with Odoo 17 / 18 / 19 (no OWL dependency — plain vanilla JS).
 */

(function () {
    "use strict";

    const BARCODE_TIMEOUT = 80;   // ms — max gap between chars for a scanner burst
    const MIN_BARCODE_LEN = 3;    // min chars to be considered a barcode

    let _buffer = "";
    let _lastKeyTime = 0;
    let _timer = null;

    /**
     * Return the barcode main input element if the scan wizard is open.
     * @returns {HTMLInputElement|null}
     */
    function getWizardInput() {
        return document.querySelector(".o_barcode_scan_wizard #barcode_main_input input") ||
               document.querySelector(".o_barcode_scan_wizard .o_barcode_input_field input");
    }

    /**
     * Return the Scan trigger button inside the wizard.
     * @returns {HTMLButtonElement|null}
     */
    function getScanButton() {
        return document.querySelector(".o_barcode_scan_wizard #barcode_scan_trigger_btn") ||
               document.querySelector(".o_barcode_scan_wizard .o_barcode_scan_btn");
    }

    /**
     * Submit the barcode to the wizard by populating the input and clicking Scan.
     * @param {string} barcode
     */
    function submitBarcode(barcode) {
        const input = getWizardInput();
        const btn = getScanButton();

        if (!input || !btn) {
            // Wizard not open — focus the input if it exists for manual entry
            if (input) {
                input.focus();
            }
            return;
        }

        // If the input is already active (user typing manually), don't interfere
        if (document.activeElement === input) {
            // The field already has the value; just click Scan
            btn.click();
            return;
        }

        // Set the native input value and dispatch React/Vue/OWL-compatible events
        const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
            window.HTMLInputElement.prototype, "value"
        ).set;
        nativeInputValueSetter.call(input, barcode);

        input.dispatchEvent(new Event("input", { bubbles: true }));
        input.dispatchEvent(new Event("change", { bubbles: true }));

        // Small delay to let the framework pick up the new value before the click
        setTimeout(() => btn.click(), 50);
    }

    /**
     * Flush the accumulated barcode buffer.
     */
    function flushBuffer() {
        const barcode = _buffer.trim();
        _buffer = "";
        _timer = null;

        if (barcode.length >= MIN_BARCODE_LEN) {
            submitBarcode(barcode);
        }
    }

    /**
     * Global keydown handler — accumulates scanner bursts.
     * @param {KeyboardEvent} e
     */
    function onKeyDown(e) {
        const now = Date.now();

        // If the active element is a text input (other than the barcode wizard field),
        // don't intercept normal typing.
        const active = document.activeElement;
        const isWizardInput = active && (
            active.closest(".o_barcode_scan_wizard") ||
            active.id === "barcode_main_input"
        );
        const isOtherInput = !isWizardInput && (
            active && (
                active.tagName === "INPUT" ||
                active.tagName === "TEXTAREA" ||
                active.contentEditable === "true"
            )
        );

        if (isOtherInput) {
            return;
        }

        // Gap too large → reset buffer (user typed slowly, not a scanner burst)
        if (_timer && (now - _lastKeyTime) > BARCODE_TIMEOUT) {
            clearTimeout(_timer);
            _buffer = "";
            _timer = null;
        }

        _lastKeyTime = now;

        if (e.key === "Enter") {
            if (_timer) clearTimeout(_timer);
            flushBuffer();
            return;
        }

        // Ignore modifier-only keys
        if (e.key.length !== 1) {
            return;
        }

        _buffer += e.key;

        // Reset the flush timer
        if (_timer) clearTimeout(_timer);
        _timer = setTimeout(flushBuffer, BARCODE_TIMEOUT * 3);
    }

    // ── Auto-focus the wizard input whenever the dialog opens ─────────────
    function setupAutoFocus() {
        const targetNode = document.body || document.documentElement;
        if (!targetNode) return;

        const observer = new MutationObserver(function (mutations) {
            for (const mutation of mutations) {
                for (const node of mutation.addedNodes) {
                    if (node.nodeType !== 1) continue;
                    const wizardInput = node.querySelector
                        ? node.querySelector(".o_barcode_scan_wizard #barcode_main_input input") ||
                          node.querySelector(".o_barcode_scan_wizard .o_barcode_input_field input")
                        : null;
                    if (wizardInput) {
                        setTimeout(() => wizardInput.focus(), 150);
                    }
                }
            }
        });
        observer.observe(targetNode, { childList: true, subtree: true });
    }

    // ── Bootstrap ─────────────────────────────────────────────────────────
    document.addEventListener("keydown", onKeyDown, true);
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", setupAutoFocus);
    } else {
        setupAutoFocus();
    }

    console.info("[custom_barcode] Barcode handler active (USB scanner listener).");
})();
