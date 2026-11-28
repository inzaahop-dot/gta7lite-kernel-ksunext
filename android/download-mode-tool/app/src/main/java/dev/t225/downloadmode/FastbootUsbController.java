package dev.t225.downloadmode;

import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

final class FastbootUsbController {
    private FastbootUsbController() {}

    static String getInfo(UsbManager manager, UsbDevice device) throws IOException {
        if (device == null || !manager.hasPermission(device)) throw new IOException("USB permission required");
        UsbInterface intf = null;
        UsbEndpoint in = null, out = null;
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface candidate = device.getInterface(i);
            if (candidate.getInterfaceClass() != 0xFF || candidate.getInterfaceSubclass() != 0x42
                    || candidate.getInterfaceProtocol() != 0x03) continue;
            UsbEndpoint candidateIn = null, candidateOut = null;
            for (int j = 0; j < candidate.getEndpointCount(); j++) {
                UsbEndpoint ep = candidate.getEndpoint(j);
                if (ep.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                if (ep.getDirection() == UsbConstants.USB_DIR_IN) candidateIn = ep;
                if (ep.getDirection() == UsbConstants.USB_DIR_OUT) candidateOut = ep;
            }
            if (candidateIn != null && candidateOut != null) {
                intf = candidate; in = candidateIn; out = candidateOut; break;
            }
        }
        if (intf == null) throw new IOException("Fastboot USB interface not found");
        UsbDeviceConnection connection = manager.openDevice(device);
        if (connection == null) throw new IOException("Could not open USB device");
        try {
            if (!connection.claimInterface(intf, true)) throw new IOException("Could not claim Fastboot interface");
            StringBuilder result = new StringBuilder();
            query(connection, out, in, "getvar:version", result);
            query(connection, out, in, "getvar:product", result);
            query(connection, out, in, "getvar:unlocked", result);
            return result.toString().trim();
        } finally {
            connection.releaseInterface(intf);
            connection.close();
        }
    }

    private static void query(UsbDeviceConnection connection, UsbEndpoint out, UsbEndpoint in,
                              String command, StringBuilder result) throws IOException {
        byte[] bytes = command.getBytes(StandardCharsets.US_ASCII);
        int sent = connection.bulkTransfer(out, bytes, bytes.length, 3000);
        if (sent != bytes.length) throw new IOException("Fastboot write failed for " + command);
        ByteArrayOutputStream response = new ByteArrayOutputStream();
        long deadline = System.currentTimeMillis() + 5000L;
        boolean complete = false;
        while (!complete && System.currentTimeMillis() < deadline) {
            byte[] buffer = new byte[Math.max(64, in.getMaxPacketSize())];
            int count = connection.bulkTransfer(in, buffer, buffer.length, 1000);
            if (count <= 0) continue;
            String packet = new String(buffer, 0, count, StandardCharsets.US_ASCII);
            if (packet.length() >= 4) {
                String type = packet.substring(0, 4);
                String payload = packet.substring(4);
                if ("INFO".equals(type)) {
                    response.write(payload.getBytes(StandardCharsets.UTF_8), 0, payload.length());
                } else if ("OKAY".equals(type)) {
                    response.write(payload.getBytes(StandardCharsets.UTF_8), 0, payload.length());
                    complete = true;
                } else if ("FAIL".equals(type)) {
                    throw new IOException("Fastboot " + command + ": " + payload);
                } else if ("DATA".equals(type)) {
                    throw new IOException("Unexpected DATA response for read-only query");
                }
            }
        }
        if (!complete) throw new IOException("Fastboot response timeout for " + command);
        result.append(command).append(" = ")
                .append(response.toString(StandardCharsets.UTF_8.name()).trim()).append('\n');
    }
}
