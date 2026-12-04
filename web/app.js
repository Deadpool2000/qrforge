$(function () {
    "use strict";

    const Payloads = window.QRPayloads;
    const Renderer = window.QRRenderer;
    const SIZE_PRESETS = [256, 512, 1024, 2048];

    const state = {
        activeType: "url",
        activeSocial: "facebook",
        customTemplate: "raw",
        fgColor: "#111827",
        bgColor: "#FFFFFF",
        syncingSize: false,
    };

    const $previewCanvas = $("#qrPreviewCanvas");
    const $previewPlaceholder = $("#previewPlaceholder");
    const $statusBanner = $("#statusBanner");
    const $statusBar = $("#statusBar");
    const $targetHint = $("#targetHint");

    function setStatusBar(message) {
        $statusBar.text(message);
    }

    function clearBanner() {
        $statusBanner.addClass("hidden").removeClass("error success").text("");
    }

    function showError(message) {
        $statusBanner
            .removeClass("hidden success")
            .addClass("error")
            .text(message);
    }

    function showSuccess(message) {
        $statusBanner
            .removeClass("hidden error")
            .addClass("success")
            .text(message);
    }

    function showPlaceholder(message) {
        $previewCanvas.addClass("hidden");
        $previewPlaceholder.removeClass("hidden").text(message);
    }

    function readConfig() {
        const rawSize = parseInt($("#customSizeInput").val(), 10);
        const rawBorder = parseInt($("#borderInput").val(), 10);
        return {
            size: Number.isNaN(rawSize) ? 0 : rawSize,
            imageFormat: $("#formatSelect").val() || "png",
            errorCorrection: $("#ecSelect").val() || "M",
            border: Number.isNaN(rawBorder) ? -1 : rawBorder,
            fgColor: state.fgColor,
            bgColor: state.bgColor,
            filename: $("#filenameInput").val() || "qr_code",
        };
    }

    function refreshTargetHint() {
        const cfg = readConfig();
        const stem = Payloads.sanitizeFilename(cfg.filename);
        const sizeDisplay = cfg.size > 0 ? `${cfg.size}\u00d7${cfg.size}` : "invalid";
        $targetHint.text(`${stem}.${cfg.imageFormat} (${sizeDisplay})`);
    }

    function buildActivePayload() {
        switch (state.activeType) {
            case "url":
                return Payloads.buildUrlPayload($("#urlInput").val());

            case "contact": {
                const urls = [];
                $("#contactUrlsContainer .contact-url-input").each(function () {
                    const val = $(this).val().trim();
                    if (val) urls.push(val);
                });
                return Payloads.buildContactPayload({
                    firstName: $("#cFirstName").val(),
                    lastName: $("#cLastName").val(),
                    prefix: $("#cPrefix").val(),
                    organization: $("#cOrganization").val(),
                    jobTitle: $("#cJobTitle").val(),
                    email: $("#cEmail").val(),
                    phone: $("#cPhone").val(),
                    mobilePhone: $("#cMobile").val(),
                    fax: $("#cFax").val(),
                    street: $("#cStreet").val(),
                    city: $("#cCity").val(),
                    region: $("#cRegion").val(),
                    postcode: $("#cPostcode").val(),
                    country: $("#cCountry").val(),
                    urls,
                });
            }

            case "social":
                return Payloads.buildSocialPayload(state.activeSocial, $("#socialInput").val());

            case "plain_text":
                return Payloads.buildTextPayload($("#plainTextInput").val());

            case "phone":
                return Payloads.buildPhonePayload($("#phoneInput").val());

            case "custom":
                return Payloads.buildCustomPayload({
                    template: state.customTemplate,
                    rawText: $("#customRawInput").val(),
                    wifiSsid: $("#wifiSsid").val(),
                    wifiPassword: $("#wifiPassword").val(),
                    wifiSecurity: $("#wifiSecurity").val(),
                    wifiHidden: $("#wifiHidden").is(":checked"),
                    emailTo: $("#emailTo").val(),
                    emailSubject: $("#emailSubject").val(),
                    emailBody: $("#emailBody").val(),
                    smsNumber: $("#smsNumber").val(),
                    smsMessage: $("#smsMessage").val(),
                    geoLat: $("#geoLat").val(),
                    geoLon: $("#geoLon").val(),
                });

            default:
                throw new Payloads.PayloadValidationError("Unsupported QR type.");
        }
    }

    function suggestedFilenameForActiveForm() {
        switch (state.activeType) {
            case "url": {
                const raw = $("#urlInput").val().trim();
                if (!raw) return "url_qr";
                try {
                    const parsed = new URL(raw.includes("://") ? raw : `https://${raw}`);
                    const host = parsed.hostname.replace(/^www\./, "").replace(/\./g, "_");
                    return host ? `${host}_qr` : "url_qr";
                } catch (_err) {
                    return "url_qr";
                }
            }
            case "contact": {
                const parts = [$("#cFirstName").val().trim(), $("#cLastName").val().trim()].filter(Boolean);
                return parts.length ? `${parts.join("_")}_contact` : "contact_qr";
            }
            case "social":
                return `${state.activeSocial}_social_qr`;
            case "plain_text":
                return "text_qr";
            case "phone": {
                const digits = $("#phoneInput").val().replace(/[^0-9]/g, "");
                return digits ? `phone_${digits}` : "phone_qr";
            }
            case "custom": {
                if (state.customTemplate === "wifi") {
                    const ssid = $("#wifiSsid").val().trim();
                    if (ssid) return `wifi_${ssid}`;
                }
                return `${state.customTemplate}_qr`;
            }
            default:
                return "qr_code";
        }
    }

    function refreshPreview() {
        refreshTargetHint();
        let payload;
        let config;
        try {
            payload = buildActivePayload();
            config = readConfig();
            // Render preview at crisp 220px for fast live updates while validating configured size
            if (config.size < Renderer.MIN_QR_SIZE || config.size > Renderer.MAX_QR_SIZE) {
                throw new Error(`Size must be between ${Renderer.MIN_QR_SIZE} and ${Renderer.MAX_QR_SIZE} pixels.`);
            }
            if (config.border < Renderer.MIN_BORDER || config.border > Renderer.MAX_BORDER) {
                throw new Error(`Border must be between ${Renderer.MIN_BORDER} and ${Renderer.MAX_BORDER} modules.`);
            }
            Renderer.renderQrToCanvas(payload, config, $previewCanvas[0], 220);
        } catch (err) {
            showPlaceholder(err.message || "Fill in the fields to preview your QR code");
            return;
        }

        clearBanner();
        $previewPlaceholder.addClass("hidden");
        $previewCanvas.removeClass("hidden");
    }

    function updateContactBadge() {
        const first = $("#cFirstName").val().trim();
        const last = $("#cLastName").val().trim();
        const prefix = $("#cPrefix").val().trim();
        const title = $("#cJobTitle").val().trim();
        const org = $("#cOrganization").val().trim();

        const fullName = [prefix, first, last].filter(Boolean).join(" ") || "John Doe";
        const initials = ((first.slice(0, 1) + last.slice(0, 1)) || "JD").toUpperCase();

        $("#contactInitials").text(initials);
        $("#badgeName").text(fullName);
        $("#badgeTitle").text(title || "Your Title");
        $("#badgeOrg").text(org || "Your Organization");
    }

    function updateSocialLabels() {
        const info = Payloads.SOCIAL_PLATFORMS[state.activeSocial];
        $("#socialInputLabel").text(`Enter your ${info.name} URL`);
        $("#socialInput").attr("placeholder", `Try something like ${info.placeholder}`);
        $("#socialExampleHint").html(`Platform: ${info.name}  &bull;  Example: ${info.placeholder}`);
    }

    function updatePlainTextCounter() {
        const count = $("#plainTextInput").val().length;
        $("#charCountLabel").text(`${count} character${count === 1 ? "" : "s"}`);
    }

    function resetCurrentForm() {
        switch (state.activeType) {
            case "url":
                $("#urlInput").val("");
                break;
            case "contact":
                $(".contact-field").val("");
                const $rows = $("#contactUrlsContainer .url-row");
                $rows.slice(1).remove();
                $rows.first().find(".contact-url-input").val("");
                updateContactBadge();
                break;
            case "social":
                $("#socialInput").val("");
                break;
            case "plain_text":
                $("#plainTextInput").val("");
                updatePlainTextCounter();
                break;
            case "phone":
                $("#phoneInput").val("");
                break;
            case "custom":
                $("#customRawInput").val("");
                $("#wifiSsid, #wifiPassword").val("");
                $("#wifiHidden").prop("checked", false);
                $("#emailTo, #emailSubject, #emailBody").val("");
                $("#smsNumber, #smsMessage").val("");
                $("#geoLat, #geoLon").val("");
                break;
        }
        clearBanner();
        refreshPreview();
        setStatusBar("Cleared current form");
    }

    function setActiveType(nextType) {
        if (!nextType || nextType === state.activeType) return;

        state.activeType = nextType;
        $(".type-btn").removeClass("active");
        $(`.type-btn[data-type="${nextType}"]`).addClass("active");
        $("#mobileTypeSelect").val(nextType);

        $(".form-pane").removeClass("active");
        $(`.form-pane[data-form="${nextType}"]`).addClass("active");

        clearBanner();
        refreshPreview();
    }

    // Type selector tabs (desktop) & dropdown (mobile/tablet)
    $(".type-btn").on("click", function () {
        setActiveType($(this).data("type"));
    });

    $("#mobileTypeSelect").on("change", function () {
        setActiveType($(this).val());
    });

    // Mobile/tablet quick jump between form and preview
    $("#jumpToPreviewBtn").on("click", function () {
        const el = document.getElementById("previewSection");
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    $("#backToFormBtn").on("click", function () {
        const el = document.getElementById("formSection");
        if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    // Reset button
    $("#resetFormBtn").on("click", resetCurrentForm);

    // URL, Phone live inputs
    $("#urlInput, #phoneInput").on("input", refreshPreview);

    // Contact fields + live badge
    $(document).on("input", ".contact-field, .contact-url-input", function () {
        updateContactBadge();
        refreshPreview();
    });

    $("#addContactUrlBtn").on("click", function () {
        const $row = $(`
            <div class="url-row">
                <input type="text" class="input-control contact-url-input" placeholder="https://yourwebsite.com or social profile">
                <button type="button" class="btn-secondary remove-url-btn" title="Remove URL">-</button>
            </div>
        `);
        $("#contactUrlsContainer").append($row);
    });

    $(document).on("click", ".remove-url-btn", function () {
        $(this).closest(".url-row").remove();
        refreshPreview();
    });

    // Social platform selector
    $(".social-btn").on("click", function () {
        state.activeSocial = $(this).data("platform");
        $(".social-btn").removeClass("active");
        $(this).addClass("active");
        updateSocialLabels();
        refreshPreview();
    });

    $("#socialInput").on("input", refreshPreview);

    // Plain Text
    $("#plainTextInput").on("input", function () {
        updatePlainTextCounter();
        refreshPreview();
    });

    // Custom form
    $("#customTemplateSelect").on("change", function () {
        state.customTemplate = $(this).val();
        $(".custom-subpane").removeClass("active");
        $(`.custom-subpane[data-template="${state.customTemplate}"]`).addClass("active");
        refreshPreview();
    });

    $("#wifiSecurity").on("change", function () {
        const isNoPass = String($(this).val()).toLowerCase() === "nopass";
        $("#wifiPassword").prop("disabled", isNoPass);
        refreshPreview();
    });

    $("#customRawInput, #wifiSsid, #wifiPassword, #emailTo, #emailSubject, #emailBody, #smsNumber, #smsMessage, #geoLat, #geoLon")
        .on("input", refreshPreview);
    $("#wifiHidden").on("change", refreshPreview);

    // Preview & Export controls
    $("#sizePresetSelect").on("change", function () {
        if (state.syncingSize) return;
        const val = $(this).val();
        if (val !== "custom") {
            state.syncingSize = true;
            $("#customSizeInput").val(val);
            state.syncingSize = false;
            refreshPreview();
        }
    });

    $("#customSizeInput").on("input", function () {
        if (state.syncingSize) return;
        const num = parseInt($(this).val(), 10);
        state.syncingSize = true;
        if (SIZE_PRESETS.includes(num)) {
            $("#sizePresetSelect").val(String(num));
        } else {
            $("#sizePresetSelect").val("custom");
        }
        state.syncingSize = false;
        refreshPreview();
    }).on("blur", function () {
        let num = parseInt($(this).val(), 10);
        if (Number.isNaN(num)) num = 512;
        num = Math.max(Renderer.MIN_QR_SIZE, Math.min(Renderer.MAX_QR_SIZE, num));
        $(this).val(num);
        $("#sizePresetSelect").val(SIZE_PRESETS.includes(num) ? String(num) : "custom");
        refreshPreview();
    });

    $("#formatSelect, #ecSelect").on("change", refreshPreview);

    $("#borderInput").on("input", refreshPreview).on("blur", function () {
        let val = parseInt($(this).val(), 10);
        if (Number.isNaN(val)) val = 4;
        val = Math.max(Renderer.MIN_BORDER, Math.min(Renderer.MAX_BORDER, val));
        $(this).val(val);
        refreshPreview();
    });

    $("#fgColorInput").on("input change", function () {
        state.fgColor = String($(this).val()).toUpperCase();
        $("#fgSwatch").css("background-color", state.fgColor);
        $("#fgColorText").text(`FG ${state.fgColor}`);
        refreshPreview();
    });

    $("#bgColorInput").on("input change", function () {
        state.bgColor = String($(this).val()).toUpperCase();
        $("#bgSwatch").css("background-color", state.bgColor);
        $("#bgColorText").text(`BG ${state.bgColor}`);
        refreshPreview();
    });

    $("#filenameInput").on("input", refreshTargetHint);

    $("#autoNameBtn").on("click", function () {
        const suggested = suggestedFilenameForActiveForm();
        $("#filenameInput").val(Payloads.sanitizeFilename(suggested));
        refreshTargetHint();
    });

    $("#copyImageBtn").on("click", async function () {
        let payload;
        try {
            payload = buildActivePayload();
        } catch (err) {
            showError(err.message);
            setStatusBar(`Validation error: ${err.message}`);
            return;
        }

        const config = readConfig();
        try {
            await Renderer.copyQrToClipboard(payload, config);
            showSuccess(`Copied QR image (${config.size}\u00d7${config.size} PNG) to clipboard`);
            setStatusBar("QR image copied to clipboard");
        } catch (err) {
            showError(err.message || "Failed to copy QR code.");
            setStatusBar(`Copy failed: ${err.message}`);
        }
    });

    $("#saveQrBtn").on("click", async function () {
        let payload;
        try {
            payload = buildActivePayload();
        } catch (err) {
            showError(err.message);
            setStatusBar(`Validation error: ${err.message}`);
            return;
        }

        const config = readConfig();
        try {
            const result = await Renderer.downloadQrImage(payload, config);
            showSuccess(`Saved: ${result.filename} (${result.size}\u00d7${result.size})`);
            setStatusBar(`QR code downloaded as ${result.filename}`);
        } catch (err) {
            showError(`Failed to save QR code: ${err.message}`);
            setStatusBar(`Save failed: ${err.message}`);
        }
    });

    // Initial state
    updateSocialLabels();
    updateContactBadge();
    updatePlainTextCounter();
    refreshPreview();
});
