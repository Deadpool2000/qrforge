(function (root) {
    "use strict";

    const MIN_QR_SIZE = 128;
    const MAX_QR_SIZE = 4096;
    const MIN_BORDER = 0;
    const MAX_BORDER = 12;

    function hexToRgb(hex) {
        const cleaned = String(hex || "").replace(/^#/, "");
        if (!/^[0-9a-fA-F]{6}$/.test(cleaned)) {
            return [17, 24, 39];
        }
        return [
            parseInt(cleaned.slice(0, 2), 16),
            parseInt(cleaned.slice(2, 4), 16),
            parseInt(cleaned.slice(4, 6), 16),
        ];
    }

    function createQrMatrix(payload, errorCorrection) {
        if (typeof root.qrcode !== "function") {
            throw new Error("QR library failed to load. Check your internet connection.");
        }

        const cleaned = String(payload || "");
        if (!cleaned.trim()) {
            throw new Error("Cannot generate a QR code from an empty payload.");
        }

        if (root.qrcode.stringToBytesFuncs && root.qrcode.stringToBytesFuncs["UTF-8"]) {
            root.qrcode.stringToBytes = root.qrcode.stringToBytesFuncs["UTF-8"];
        }

        const ec = ["L", "M", "Q", "H"].includes(errorCorrection) ? errorCorrection : "M";
        const qr = root.qrcode(0, ec);
        qr.addData(cleaned);
        qr.make();
        return qr;
    }

    /**
     * Render a crisp QR code into the provided canvas using nearest-neighbor module mapping.
     * Mirrors Pillow's Image.Resampling.NEAREST so edges remain sharp at any target size.
     */
    function renderQrToCanvas(payload, config, canvas, targetSizeOverride) {
        const size = Number(targetSizeOverride || config.size);
        const border = Number(config.border);

        if (!Number.isFinite(size) || size < MIN_QR_SIZE || size > MAX_QR_SIZE) {
            throw new Error(`Size must be between ${MIN_QR_SIZE} and ${MAX_QR_SIZE} pixels.`);
        }

        if (!Number.isFinite(border) || border < MIN_BORDER || border > MAX_BORDER) {
            throw new Error(`Border must be between ${MIN_BORDER} and ${MAX_BORDER} modules.`);
        }

        const qr = createQrMatrix(payload, config.errorCorrection);
        const moduleCount = qr.getModuleCount();
        const totalModules = moduleCount + border * 2;

        const [fgR, fgG, fgB] = hexToRgb(config.fgColor || "#111827");
        const [bgR, bgG, bgB] = hexToRgb(config.bgColor || "#FFFFFF");

        canvas.width = size;
        canvas.height = size;
        const ctx = canvas.getContext("2d");
        const imgData = ctx.createImageData(size, size);
        const data = imgData.data;

        const coordMap = new Int32Array(size);
        for (let i = 0; i < size; i++) {
            coordMap[i] = Math.floor((i * totalModules) / size);
        }

        for (let y = 0; y < size; y++) {
            const modRow = coordMap[y] - border;
            const rowOffset = y * size * 4;
            const inRowBounds = modRow >= 0 && modRow < moduleCount;

            for (let x = 0; x < size; x++) {
                const modCol = coordMap[x] - border;
                const dark = inRowBounds && modCol >= 0 && modCol < moduleCount && qr.isDark(modRow, modCol);
                const idx = rowOffset + x * 4;
                if (dark) {
                    data[idx] = fgR;
                    data[idx + 1] = fgG;
                    data[idx + 2] = fgB;
                } else {
                    data[idx] = bgR;
                    data[idx + 1] = bgG;
                    data[idx + 2] = bgB;
                }
                data[idx + 3] = 255;
            }
        }

        ctx.putImageData(imgData, 0, 0);
        return canvas;
    }

    function getMimeAndExtension(imageFormat) {
        switch (imageFormat) {
            case "jpg":
                return { mime: "image/jpeg", ext: "jpg", quality: 0.95 };
            case "webp":
                return { mime: "image/webp", ext: "webp", quality: 0.95 };
            case "png":
            default:
                return { mime: "image/png", ext: "png", quality: 1.0 };
        }
    }

    function canvasToBlob(canvas, mime, quality) {
        return new Promise((resolve, reject) => {
            canvas.toBlob(
                (blob) => {
                    if (blob) {
                        resolve(blob);
                    } else {
                        reject(new Error("Failed to encode QR image."));
                    }
                },
                mime,
                quality
            );
        });
    }

    async function downloadQrImage(payload, config) {
        const exportCanvas = document.createElement("canvas");
        renderQrToCanvas(payload, config, exportCanvas);

        const { mime, ext, quality } = getMimeAndExtension(config.imageFormat);
        const blob = await canvasToBlob(exportCanvas, mime, quality);
        const stem = root.QRPayloads.sanitizeFilename(config.filename);
        const downloadName = `${stem}.${ext}`;

        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = downloadName;
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);

        return { filename: downloadName, size: config.size };
    }

    async function copyQrToClipboard(payload, config) {
        if (!navigator.clipboard || typeof ClipboardItem === "undefined") {
            throw new Error("Clipboard image copy is not supported in this browser.");
        }
        const exportCanvas = document.createElement("canvas");
        renderQrToCanvas(payload, config, exportCanvas);
        const blob = await canvasToBlob(exportCanvas, "image/png", 1.0);
        await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
    }

    root.QRRenderer = {
        MIN_QR_SIZE,
        MAX_QR_SIZE,
        MIN_BORDER,
        MAX_BORDER,
        renderQrToCanvas,
        downloadQrImage,
        copyQrToClipboard,
    };
})(window);
