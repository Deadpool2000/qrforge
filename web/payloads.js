(function (root) {
    "use strict";

    class PayloadValidationError extends Error {
        constructor(message) {
            super(message);
            this.name = "PayloadValidationError";
        }
    }

    const SOCIAL_PLATFORMS = {
        facebook: {
            platform: "facebook",
            name: "Facebook",
            shortLabel: "FB",
            accentColor: "#1877F2",
            placeholder: "https://facebook.com/yourname",
            baseUrl: "https://facebook.com/",
        },
        youtube: {
            platform: "youtube",
            name: "YouTube",
            shortLabel: "YT",
            accentColor: "#FF0000",
            placeholder: "https://youtube.com/@yourchannel",
            baseUrl: "https://youtube.com/@",
        },
        instagram: {
            platform: "instagram",
            name: "Instagram",
            shortLabel: "IG",
            accentColor: "#E4405F",
            placeholder: "https://instagram.com/yourhandle",
            baseUrl: "https://instagram.com/",
        },
        whatsapp: {
            platform: "whatsapp",
            name: "WhatsApp",
            shortLabel: "WA",
            accentColor: "#25D366",
            placeholder: "https://wa.me/15551234567",
            baseUrl: "https://wa.me/",
        },
        x: {
            platform: "x",
            name: "X (Twitter)",
            shortLabel: "X",
            accentColor: "#111827",
            placeholder: "https://x.com/yourhandle",
            baseUrl: "https://x.com/",
        },
        linkedin: {
            platform: "linkedin",
            name: "LinkedIn",
            shortLabel: "in",
            accentColor: "#0A66C2",
            placeholder: "https://linkedin.com/in/yourname",
            baseUrl: "https://linkedin.com/in/",
        },
        snapchat: {
            platform: "snapchat",
            name: "Snapchat",
            shortLabel: "SC",
            accentColor: "#D97706",
            placeholder: "https://snapchat.com/add/yourname",
            baseUrl: "https://snapchat.com/add/",
        },
        tiktok: {
            platform: "tiktok",
            name: "TikTok",
            shortLabel: "TT",
            accentColor: "#0F172A",
            placeholder: "https://tiktok.com/@yourhandle",
            baseUrl: "https://tiktok.com/@",
        },
        spotify: {
            platform: "spotify",
            name: "Spotify",
            shortLabel: "SP",
            accentColor: "#1DB954",
            placeholder: "https://open.spotify.com/user/yourname",
            baseUrl: "https://open.spotify.com/",
        },
    };

    const PHONE_PATTERN = /^\+?[0-9\s().-]{3,25}$/;
    const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
    const INVALID_FILENAME_CHARS = /[<>:"/\\|?*\x00-\x1f]/g;
    const KNOWN_EXTENSIONS = [".png", ".jpg", ".jpeg", ".webp"];

    function normalizeUrl(rawUrl, defaultScheme = "https://") {
        let cleaned = String(rawUrl || "").trim();
        if (!cleaned) {
            throw new PayloadValidationError("URL cannot be empty.");
        }

        if (!cleaned.includes("://")) {
            cleaned = `${defaultScheme}${cleaned}`;
        }

        let parsed;
        try {
            parsed = new URL(cleaned);
        } catch (_err) {
            throw new PayloadValidationError("Please enter a valid URL (e.g. https://example.com).");
        }

        if ((parsed.protocol !== "http:" && parsed.protocol !== "https:") || !parsed.hostname || !parsed.hostname.includes(".")) {
            throw new PayloadValidationError("Please enter a valid URL (e.g. https://example.com).");
        }

        return cleaned;
    }

    function buildUrlPayload(url) {
        return normalizeUrl(url);
    }

    function escapeVcard(value) {
        return String(value || "")
            .trim()
            .replace(/\\/g, "\\\\")
            .replace(/\r\n/g, "\\n")
            .replace(/\n/g, "\\n")
            .replace(/;/g, "\\;")
            .replace(/,/g, "\\,");
    }

    function buildContactPayload(contact) {
        const first = String(contact.firstName || "").trim();
        if (!first) {
            throw new PayloadValidationError("First name is required for Contact QR codes.");
        }

        const email = String(contact.email || "").trim();
        if (email && !EMAIL_PATTERN.test(email)) {
            throw new PayloadValidationError("Please enter a valid email address.");
        }

        const last = String(contact.lastName || "").trim();
        const prefix = String(contact.prefix || "").trim();
        const fullName = [prefix, first, last].filter(Boolean).join(" ");

        const lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            `N:${escapeVcard(last)};${escapeVcard(first)};;${escapeVcard(prefix)};`,
            `FN:${escapeVcard(fullName)}`,
        ];

        const org = String(contact.organization || "").trim();
        const title = String(contact.jobTitle || "").trim();
        const phone = String(contact.phone || "").trim();
        const mobile = String(contact.mobilePhone || "").trim();
        const fax = String(contact.fax || "").trim();

        if (org) lines.push(`ORG:${escapeVcard(org)}`);
        if (title) lines.push(`TITLE:${escapeVcard(title)}`);
        if (email) lines.push(`EMAIL;TYPE=INTERNET:${escapeVcard(email)}`);
        if (phone) lines.push(`TEL;TYPE=WORK,VOICE:${escapeVcard(phone)}`);
        if (mobile) lines.push(`TEL;TYPE=CELL,VOICE:${escapeVcard(mobile)}`);
        if (fax) lines.push(`TEL;TYPE=FAX:${escapeVcard(fax)}`);

        const addrParts = [
            String(contact.street || "").trim(),
            String(contact.city || "").trim(),
            String(contact.region || "").trim(),
            String(contact.postcode || "").trim(),
            String(contact.country || "").trim(),
        ];
        if (addrParts.some(Boolean)) {
            lines.push(`ADR;TYPE=WORK:;;${addrParts.map(escapeVcard).join(";")}`);
        }

        const urls = Array.isArray(contact.urls) ? contact.urls : [];
        for (const rawUrl of urls) {
            let cleanedUrl = String(rawUrl || "").trim();
            if (cleanedUrl) {
                if (!cleanedUrl.includes("://") && cleanedUrl.includes(".")) {
                    cleanedUrl = `https://${cleanedUrl}`;
                }
                lines.push(`URL:${cleanedUrl}`);
            }
        }

        lines.push("END:VCARD");
        return lines.join("\n");
    }

    function buildSocialPayload(platform, value) {
        const info = SOCIAL_PLATFORMS[platform];
        if (!info) {
            throw new PayloadValidationError(`Unsupported social platform: ${platform}`);
        }

        const cleaned = String(value || "").trim();
        if (!cleaned) {
            throw new PayloadValidationError(`Please enter your ${info.name} URL or handle.`);
        }

        if (cleaned.includes("://") || cleaned.includes(".")) {
            return normalizeUrl(cleaned);
        }

        const handle = cleaned.replace(/^@+/, "").replace(/^\/+|\/+$/g, "");
        if (!handle) {
            throw new PayloadValidationError("Please enter a valid social handle or URL.");
        }

        return `${info.baseUrl}${handle}`;
    }

    function buildTextPayload(text) {
        const cleaned = String(text || "").trim();
        if (!cleaned) {
            throw new PayloadValidationError("Plain text cannot be empty.");
        }
        return cleaned;
    }

    function buildPhonePayload(phone) {
        let cleaned = String(phone || "").trim();
        if (!cleaned) {
            throw new PayloadValidationError("Phone number cannot be empty.");
        }

        if (cleaned.toLowerCase().startsWith("tel:")) {
            cleaned = cleaned.slice(4).trim();
        }

        if (!PHONE_PATTERN.test(cleaned)) {
            throw new PayloadValidationError("Please enter a valid phone number (e.g. +1 555 123 4567).");
        }

        const compact = cleaned.replace(/[\s().-]/g, "");
        return `tel:${compact}`;
    }

    function escapeWifi(value) {
        return String(value || "")
            .replace(/\\/g, "\\\\")
            .replace(/;/g, "\\;")
            .replace(/,/g, "\\,")
            .replace(/:/g, "\\:")
            .replace(/"/g, '\\"');
    }

    function buildCustomPayload(data) {
        const template = data.template || "raw";

        if (template === "raw") {
            const cleaned = String(data.rawText || "").trim();
            if (!cleaned) {
                throw new PayloadValidationError("Custom payload cannot be empty.");
            }
            return cleaned;
        }

        if (template === "wifi") {
            const ssid = String(data.wifiSsid || "").trim();
            if (!ssid) {
                throw new PayloadValidationError("Wi-Fi network name (SSID) is required.");
            }
            let security = String(data.wifiSecurity || "WPA").toUpperCase();
            if (!["WPA", "WEP", "NOPASS"].includes(security)) {
                security = "WPA";
            }
            const password = security === "NOPASS" ? "" : String(data.wifiPassword || "");
            if (security !== "NOPASS" && !password) {
                throw new PayloadValidationError("Password is required unless security is set to None.");
            }
            const hidden = data.wifiHidden ? "true" : "false";
            return `WIFI:T:${security};S:${escapeWifi(ssid)};P:${escapeWifi(password)};H:${hidden};;`;
        }

        if (template === "email") {
            const to = String(data.emailTo || "").trim();
            if (!EMAIL_PATTERN.test(to)) {
                throw new PayloadValidationError("Please enter a valid recipient email address.");
            }
            const params = [];
            const subject = String(data.emailSubject || "").trim();
            const body = String(data.emailBody || "").trim();
            if (subject) params.push(`subject=${encodeURIComponent(subject)}`);
            if (body) params.push(`body=${encodeURIComponent(body)}`);
            const query = params.length ? `?${params.join("&")}` : "";
            return `mailto:${to}${query}`;
        }

        if (template === "sms") {
            const number = String(data.smsNumber || "").trim();
            if (!PHONE_PATTERN.test(number)) {
                throw new PayloadValidationError("Please enter a valid SMS recipient number.");
            }
            const compact = number.replace(/[\s().-]/g, "");
            return `SMSTO:${compact}:${String(data.smsMessage || "").trim()}`;
        }

        if (template === "geo") {
            const latStr = String(data.geoLat || "").trim();
            const lonStr = String(data.geoLon || "").trim();
            const lat = Number(latStr);
            const lon = Number(lonStr);
            if (!latStr || !lonStr || Number.isNaN(lat) || Number.isNaN(lon)) {
                throw new PayloadValidationError("Latitude and longitude must be valid decimal numbers.");
            }
            if (!(lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180)) {
                throw new PayloadValidationError("Latitude must be in [-90, 90] and longitude in [-180, 180].");
            }
            return `geo:${lat},${lon}`;
        }

        throw new PayloadValidationError(`Unsupported custom template: ${template}`);
    }

    function sanitizeFilename(rawName, defaultName = "qr_code") {
        let name = String(rawName || "").trim();
        const lowered = name.toLowerCase();
        for (const ext of KNOWN_EXTENSIONS) {
            if (lowered.endsWith(ext)) {
                name = name.slice(0, name.length - ext.length);
                break;
            }
        }
        const cleaned = name.replace(INVALID_FILENAME_CHARS, "_").replace(/^[ .]+|[ .]+$/g, "");
        return cleaned || defaultName;
    }

    const api = {
        PayloadValidationError,
        SOCIAL_PLATFORMS,
        buildUrlPayload,
        buildContactPayload,
        buildSocialPayload,
        buildTextPayload,
        buildPhonePayload,
        buildCustomPayload,
        sanitizeFilename,
    };

    if (typeof module !== "undefined" && module.exports) {
        module.exports = api;
    } else {
        root.QRPayloads = api;
    }
})(typeof window !== "undefined" ? window : globalThis);
