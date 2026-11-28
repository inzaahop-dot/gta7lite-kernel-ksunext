package dev.t225.downloadmode;

import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

/**
 * Samsung USB diagnostics and a single non-destructive Odin/Loke identification probe.
 * The probe sends only the four ASCII bytes "ODIN" and reads the four-byte reply.
 * It does not begin a session, request PIT data, or send any firmware-related command.
 */
final class OdinUsbController {
    private static final int SAMSUNG_VID = 0x04E8;
    private static final int T225_DOWNLOAD_PID = 0x685D;

    private OdinUsbController() {}

    static String inspect(UsbManager manager, UsbDevice device) throws IOException {
        if (device == null || device.getVendorId() != SAMSUNG_VID) {
            throw new IOException("Samsung USB device was not selected");
        }
        if (!manager.hasPermission(device)) throw new IOException("USB permission required");

        StringBuilder result = new StringBuilder();
        result.append(String.format(Locale.US, "USB device: %04X:%04X\n",
                device.getVendorId(), device.getProductId()));

        UsbDeviceConnection connection = manager.openDevice(device);
        if (connection == null) throw new IOException("Android could not open the Samsung USB device");

        boolean cdcControlFound = false;
        boolean cdcDataFound = false;
        try {
            for (int i = 0; i < device.getInterfaceCount(); i++) {
                UsbInterface intf = device.getInterface(i);
                int cls = intf.getInterfaceClass();
                int sub = intf.getInterfaceSubclass();
                int protocol = intf.getInterfaceProtocol();

                if (cls == 0x02) {
                    cdcControlFound = true;
                    result.append(String.format(Locale.US,
                            "CDC-Control interface %d: class=0x%02X subclass=0x%02X protocol=0x%02X\n",
                            i, cls, sub, protocol));
                    appendEndpoints(result, intf);
                }

                if (cls != 0x0A) continue;
                cdcDataFound = true;
                result.append(String.format(Locale.US,
                        "CDC-Data interface %d: class=0x%02X subclass=0x%02X protocol=0x%02X\n",
                        i, cls, sub, protocol));

                UsbEndpoint bulkIn = null;
                UsbEndpoint bulkOut = null;
                for (int j = 0; j < intf.getEndpointCount(); j++) {
                    UsbEndpoint ep = intf.getEndpoint(j);
                    if (ep.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (ep.getDirection() == UsbConstants.USB_DIR_IN) bulkIn = ep;
                    if (ep.getDirection() == UsbConstants.USB_DIR_OUT) bulkOut = ep;
                }

                result.append(String.format(Locale.US,
                        "Bulk endpoints: IN=%s, OUT=%s\n",
                        endpointDescription(bulkIn), endpointDescription(bulkOut)));

                if (bulkIn != null && bulkOut != null) {
                    boolean claimed = connection.claimInterface(intf, true);
                    result.append("CDC-Data interface claim: ").append(claimed ? "success" : "failed").append('\n');
                    if (!claimed) throw new IOException("Android could not claim the CDC-Data interface");
                    connection.releaseInterface(intf);
                    result.append("Bulk endpoints advertise 512-byte packets: ")
                            .append(bulkIn.getMaxPacketSize() == 512 && bulkOut.getMaxPacketSize() == 512 ? "yes" : "no")
                            .append('\n');
                }
            }

            if (!cdcDataFound) throw new IOException("CDC-Data interface not found");
            result.append("CDC-Control interface present: ").append(cdcControlFound ? "yes" : "no").append('\n');
            result.append("USB open: success\n");
            result.append("No payload sent; Odin/Loke handshake was NOT attempted.\n");
            result.append("This is passive descriptor matching only; it does not prove Odin/Loke protocol support.");
            return result.toString();
        } finally {
            connection.close();
        }
    }

    /**
     * Performs only the documented initial identification exchange:
     * host -> "ODIN" (4 bytes), device -> "LOKE" (4 bytes).
     * No Odin session or subsequent command is sent.
     */
    static String handshake(UsbManager manager, UsbDevice device) throws IOException {
        if (device == null || device.getVendorId() != SAMSUNG_VID
                || device.getProductId() != T225_DOWNLOAD_PID) {
            throw new IOException("Probe is restricted to the detected SM-T225 Download Mode USB ID 04E8:685D");
        }
        if (!manager.hasPermission(device)) throw new IOException("USB permission required");

        UsbDeviceConnection connection = manager.openDevice(device);
        if (connection == null) throw new IOException("Android could not open the Samsung USB device");

        UsbInterface dataInterface = null;
        UsbEndpoint bulkIn = null;
        UsbEndpoint bulkOut = null;
        boolean claimed = false;
        try {
            for (int i = 0; i < device.getInterfaceCount(); i++) {
                UsbInterface intf = device.getInterface(i);
                if (intf.getInterfaceClass() != 0x0A) continue;
                UsbEndpoint foundIn = null;
                UsbEndpoint foundOut = null;
                for (int j = 0; j < intf.getEndpointCount(); j++) {
                    UsbEndpoint ep = intf.getEndpoint(j);
                    if (ep.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (ep.getDirection() == UsbConstants.USB_DIR_IN) foundIn = ep;
                    if (ep.getDirection() == UsbConstants.USB_DIR_OUT) foundOut = ep;
                }
                if (foundIn != null && foundOut != null) {
                    dataInterface = intf;
                    bulkIn = foundIn;
                    bulkOut = foundOut;
                    break;
                }
            }
            if (dataInterface == null) throw new IOException("CDC-Data bulk IN/OUT endpoints not found");

            claimed = connection.claimInterface(dataInterface, true);
            if (!claimed) throw new IOException("Could not claim the CDC-Data interface");

            byte[] request = "ODIN".getBytes(StandardCharsets.US_ASCII);
            int sent = connection.bulkTransfer(bulkOut, request, request.length, 1500);
            if (sent != request.length) {
                throw new IOException("ODIN probe write incomplete (bytes sent: " + sent + ")");
            }

            byte[] response = new byte[4];
            int received = connection.bulkTransfer(bulkIn, response, response.length, 2000);
            if (received != response.length) {
                throw new IOException("No complete four-byte LOKE response (bytes received: " + received + ")");
            }

            String reply = new String(response, StandardCharsets.US_ASCII);
            if (!"LOKE".equals(reply)) {
                throw new IOException("Unexpected four-byte reply: " + printable(response));
            }

            return "Odin/Loke handshake: SUCCESS\n"
                    + "Host sent: ODIN (4 bytes)\n"
                    + "Device replied: LOKE (4 bytes)\n"
                    + "No session command was sent. No PIT was requested. No firmware data was sent.";
        } finally {
            if (claimed) connection.releaseInterface(dataInterface);
            connection.close();
        }
    }

    private static String printable(byte[] bytes) {
        StringBuilder value = new StringBuilder();
        for (byte b : bytes) {
            int c = b & 0xFF;
            value.append(c >= 0x20 && c <= 0x7E ? (char) c : String.format(Locale.US, "\\x%02X", c));
        }
        return value.toString();
    }

    private static void appendEndpoints(StringBuilder result, UsbInterface intf) {
        for (int i = 0; i < intf.getEndpointCount(); i++) {
            UsbEndpoint ep = intf.getEndpoint(i);
            result.append(String.format(Locale.US, "  Endpoint %d: %s\n", i, endpointDescription(ep)));
        }
    }

    private static String endpointDescription(UsbEndpoint ep) {
        if (ep == null) return "missing";
        String direction = ep.getDirection() == UsbConstants.USB_DIR_IN ? "IN" : "OUT";
        String type;
        switch (ep.getType()) {
            case UsbConstants.USB_ENDPOINT_XFER_CONTROL: type = "control"; break;
            case UsbConstants.USB_ENDPOINT_XFER_ISOC: type = "isochronous"; break;
            case UsbConstants.USB_ENDPOINT_XFER_BULK: type = "bulk"; break;
            case UsbConstants.USB_ENDPOINT_XFER_INT: type = "interrupt"; break;
            default: type = "unknown";
        }
        return String.format(Locale.US, "%s %s 0x%02X / %d B",
                direction, type, ep.getAddress(), ep.getMaxPacketSize());
    }
}
