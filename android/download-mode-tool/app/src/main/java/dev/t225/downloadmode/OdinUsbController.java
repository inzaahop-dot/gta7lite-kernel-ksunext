package dev.t225.downloadmode;

import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;

import java.io.IOException;
import java.util.Locale;

/**
 * Read-only USB diagnostics for Samsung Download Mode candidates.
 * Opens and temporarily claims a CDC-Data interface. It sends no bytes
 * and does not perform an Odin/Loke handshake or any firmware operation.
 */
final class OdinUsbController {
    private OdinUsbController() {}

    static String inspect(UsbManager manager, UsbDevice device) throws IOException {
        if (device == null || device.getVendorId() != 0x04E8) {
            throw new IOException("Samsung USB device was not selected");
        }
        if (!manager.hasPermission(device)) throw new IOException("USB permission required");

        StringBuilder result = new StringBuilder();
        result.append(String.format(Locale.US, "USB device: %04X:%04X\\n",
                device.getVendorId(), device.getProductId()));

        UsbDeviceConnection connection = manager.openDevice(device);
        if (connection == null) throw new IOException("Android could not open the Samsung USB device");

        boolean cdcDataFound = false;
        try {
            for (int i = 0; i < device.getInterfaceCount(); i++) {
                UsbInterface intf = device.getInterface(i);
                if (intf.getInterfaceClass() != 0x0A) continue;
                cdcDataFound = true;

                UsbEndpoint bulkIn = null;
                UsbEndpoint bulkOut = null;
                for (int j = 0; j < intf.getEndpointCount(); j++) {
                    UsbEndpoint ep = intf.getEndpoint(j);
                    if (ep.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (ep.getDirection() == UsbConstants.USB_DIR_IN) bulkIn = ep;
                    if (ep.getDirection() == UsbConstants.USB_DIR_OUT) bulkOut = ep;
                }

                result.append(String.format(Locale.US,
                        "CDC-Data interface %d: bulk IN=%s, bulk OUT=%s\\n",
                        i,
                        bulkIn == null ? "missing" : String.format(Locale.US, "0x%02X / %d B", bulkIn.getAddress(), bulkIn.getMaxPacketSize()),
                        bulkOut == null ? "missing" : String.format(Locale.US, "0x%02X / %d B", bulkOut.getAddress(), bulkOut.getMaxPacketSize())));

                if (bulkIn != null && bulkOut != null) {
                    boolean claimed = connection.claimInterface(intf, true);
                    result.append("CDC-Data interface claim: ").append(claimed ? "success" : "failed").append('\\n');
                    if (!claimed) throw new IOException("Android could not claim the CDC-Data interface");
                    connection.releaseInterface(intf);
                    result.append("Bulk endpoints advertise 512-byte packets: ")
                            .append(bulkIn.getMaxPacketSize() == 512 && bulkOut.getMaxPacketSize() == 512 ? "yes" : "no")
                            .append('\\n');
                }
            }

            if (!cdcDataFound) throw new IOException("CDC-Data interface not found");
            result.append("USB open: success\\n");
            result.append("No payload sent; Odin/Loke handshake was NOT attempted.\\n");
            result.append("512-byte bulk endpoints are consistent with USB 2.0 High-Speed descriptors, ")
                    .append("but Android does not expose the negotiated link speed here.\\n");
            result.append("Samsung Download Mode candidate only — protocol support is not confirmed.");
            return result.toString();
        } finally {
            connection.close();
        }
    }
}
