package dev.t225.downloadmode;

import android.content.Context;
import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;
import android.util.Base64;

import com.cgutman.adblib.AdbBase64;
import com.cgutman.adblib.AdbConnection;
import com.cgutman.adblib.AdbCrypto;
import com.cgutman.adblib.AdbStream;

import java.io.File;
import java.io.IOException;
import java.util.concurrent.atomic.AtomicBoolean;

/** Executes a small allow-list of ADB reboot actions over USB. */
final class UsbAdbController {
    private UsbAdbController() {}

    static String reboot(Context context, UsbManager manager, UsbDevice device,
                         String destination) throws Exception {
        if (!manager.hasPermission(device)) {
            throw new SecurityException("USB permission has not been granted");
        }

        UsbInterface adbInterface = null;
        UsbEndpoint input = null;
        UsbEndpoint output = null;
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface candidate = device.getInterface(i);
            if (candidate.getInterfaceClass() == 0xFF
                    && candidate.getInterfaceSubclass() == 0x42
                    && candidate.getInterfaceProtocol() == 0x01) {
                for (int j = 0; j < candidate.getEndpointCount(); j++) {
                    UsbEndpoint endpoint = candidate.getEndpoint(j);
                    if (endpoint.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (endpoint.getDirection() == UsbConstants.USB_DIR_IN) input = endpoint;
                    if (endpoint.getDirection() == UsbConstants.USB_DIR_OUT) output = endpoint;
                }
                if (input != null && output != null) {
                    adbInterface = candidate;
                    break;
                }
            }
        }
        if (adbInterface == null) {
            throw new IOException("ADB USB interface with bulk IN/OUT endpoints was not found");
        }

        UsbDeviceConnection usb = manager.openDevice(device);
        if (usb == null) throw new IOException("Could not open the Samsung USB device");
        if (!usb.claimInterface(adbInterface, true)) {
            usb.close();
            throw new IOException("Could not claim the ADB USB interface");
        }

        UsbAdbSocket socket = new UsbAdbSocket(usb, adbInterface, input, output);
        AdbConnection adb = null;
        try {
            AdbCrypto crypto = loadOrCreateKey(context);
            adb = AdbConnection.create(socket, crypto);
            adb.connect();

            String service = "bootloader".equals(destination)
                    ? "shell:reboot bootloader"
                    : "shell:reboot";
            AdbStream stream = adb.open(service);
            return "ADB accepted " + service;
        } finally {
            if (adb != null) {
                try { adb.close(); } catch (IOException ignored) {}
            } else {
                try { socket.close(); } catch (IOException ignored) {}
            }
        }
    }

    private static AdbCrypto loadOrCreateKey(Context context) throws Exception {
        File privateKey = new File(context.getFilesDir(), "adbkey");
        File publicKey = new File(context.getFilesDir(), "adbkey.pub");
        AdbBase64 encoder = data -> Base64.encodeToString(data, Base64.NO_WRAP);
        if (privateKey.isFile() && publicKey.isFile()) {
            return AdbCrypto.loadAdbKeyPair(encoder, privateKey, publicKey);
        }
        AdbCrypto crypto = AdbCrypto.generateAdbKeyPair(encoder);
        crypto.saveAdbKeyPair(privateKey, publicKey);
        return crypto;
    }
}
