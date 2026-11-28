package dev.t225.downloadmode;

import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Read-only Samsung Odin/LOKE transport probe.
 * Sends only the four-byte ODIN greeting and verifies the LOKE reply.
 * No session, PIT, partition, erase, or firmware commands are implemented.
 */
final class OdinUsbController {
    private OdinUsbController() {}

    static String handshake(UsbManager manager, UsbDevice device) throws IOException {
        if (device == null || device.getVendorId() != 0x04E8) {
            throw new IOException("Samsung Download Mode device was not selected");
        }
        if (!manager.hasPermission(device)) throw new IOException("USB permission required");

        UsbInterface cdcData = null;
        UsbEndpoint input = null;
        UsbEndpoint output = null;
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface candidate = device.getInterface(i);
            if (candidate.getInterfaceClass() != 0x0A) continue;
            UsbEndpoint candidateIn = null;
            UsbEndpoint candidateOut = null;
            for (int j = 0; j < candidate.getEndpointCount(); j++) {
                UsbEndpoint endpoint = candidate.getEndpoint(j);
                if (endpoint.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                if (endpoint.getDirection() == UsbConstants.USB_DIR_IN) candidateIn = endpoint;
                if (endpoint.getDirection() == UsbConstants.USB_DIR_OUT) candidateOut = endpoint;
            }
            if (candidateIn != null && candidateOut != null) {
                cdcData = candidate;
                input = candidateIn;
                output = candidateOut;
                break;
            }
        }
        if (cdcData == null) {
            throw new IOException("CDC-Data interface with bulk IN/OUT endpoints not found");
        }

        UsbDeviceConnection connection = manager.openDevice(device);
        if (connection == null) throw new IOException("Could not open Samsung USB device");
        boolean claimed = false;
        try {
            claimed = connection.claimInterface(cdcData, true);
            if (!claimed) throw new IOException("Could not claim Samsung CDC-Data interface");

            byte[] greeting = "ODIN".getBytes(StandardCharsets.US_ASCII);
            int sent = connection.bulkTransfer(output, greeting, greeting.length, 4000);
            if (sent != greeting.length) {
                throw new IOException("ODIN greeting write failed (sent " + sent + "/4 bytes)");
            }

            byte[] response = new byte[64];
            int received = connection.bulkTransfer(input, response, response.length, 5000);
            if (received <= 0) throw new IOException("No LOKE response received from bootloader");
            String reply = new String(response, 0, received, StandardCharsets.US_ASCII).trim();
            if (!reply.startsWith("LOKE")) {
                throw new IOException("Unexpected bootloader reply: " + printable(reply));
            }
            return "Odin/Loke handshake successful: ODIN → LOKE.\n"
                    + String.format(java.util.Locale.US, "USB %04X:%04X, CDC-Data, IN 0x%02X / OUT 0x%02X.\n",
                    device.getVendorId(), device.getProductId(), input.getAddress(), output.getAddress())
                    + "Проверка только подтвердила связь с Download Mode. Запись прошивки не выполнялась.";
        } finally {
            if (claimed) connection.releaseInterface(cdcData);
            connection.close();
        }
    }

    private static String printable(String value) {
        return value.replaceAll("[^\\x20-\\x7E]", "?");
    }
}
