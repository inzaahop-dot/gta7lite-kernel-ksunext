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

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

final class UsbAdbController {
    private UsbAdbController() {}

    static void authenticate(Context context, UsbManager manager, UsbDevice device) throws Exception {
        try (Session session = open(context, manager, device)) {
            // A successful CNXN handshake triggers the standard Android RSA authorization prompt.
        }
    }

    static String reboot(Context context, UsbManager manager, UsbDevice device,
                         String destination) throws Exception {
        String service = "reboot:" + ("download".equals(destination) ? "download" : ("bootloader".equals(destination) ? "bootloader" : ""));
        try (Session session = open(context, manager, device)) {
            AdbStream stream = session.connection.open(service);
            try { stream.close(); } catch (IOException ignored) {}
        }
        return "ADB service sent: " + service;
    }

    static String shell(Context context, UsbManager manager, UsbDevice device,
                        String command) throws Exception {
        if (command == null || command.trim().isEmpty()) throw new IllegalArgumentException("Empty command");
        if (command.length() > 1024) throw new IllegalArgumentException("Command is too long");
        try (Session session = open(context, manager, device)) {
            AdbStream stream = session.connection.open("shell:" + command);
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            long deadline = System.currentTimeMillis() + 30000L;
            while (!stream.isClosed() && System.currentTimeMillis() < deadline) {
                try {
                    byte[] data = stream.read();
                    if (data != null && output.size() < 128 * 1024) {
                        int remaining = 128 * 1024 - output.size();
                        output.write(data, 0, Math.min(data.length, remaining));
                    }
                } catch (IOException closed) {
                    break;
                }
            }
            try { stream.close(); } catch (IOException ignored) {}
            String result = output.toString(StandardCharsets.UTF_8.name()).trim();
            if (result.isEmpty()) result = "(команда завершилась без вывода; exit code ADB shell v1 не передаётся)";
            return result;
        }
    }

    private static Session open(Context context, UsbManager manager, UsbDevice device) throws Exception {
        if (device == null || !manager.hasPermission(device)) {
            throw new SecurityException("Сначала разреши USB-доступ Android");
        }
        UsbInterface adbInterface = null;
        UsbEndpoint input = null;
        UsbEndpoint output = null;
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface candidate = device.getInterface(i);
            if (candidate.getInterfaceClass() == 0xFF
                    && candidate.getInterfaceSubclass() == 0x42
                    && candidate.getInterfaceProtocol() == 0x01) {
                UsbEndpoint candidateIn = null, candidateOut = null;
                for (int j = 0; j < candidate.getEndpointCount(); j++) {
                    UsbEndpoint endpoint = candidate.getEndpoint(j);
                    if (endpoint.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (endpoint.getDirection() == UsbConstants.USB_DIR_IN) candidateIn = endpoint;
                    if (endpoint.getDirection() == UsbConstants.USB_DIR_OUT) candidateOut = endpoint;
                }
                if (candidateIn != null && candidateOut != null) {
                    adbInterface = candidate; input = candidateIn; output = candidateOut; break;
                }
            }
        }
        if (adbInterface == null) throw new IOException("ADB USB interface with bulk IN/OUT endpoints was not found");
        UsbDeviceConnection usb = manager.openDevice(device);
        if (usb == null) throw new IOException("Could not open the Samsung USB device");
        if (!usb.claimInterface(adbInterface, true)) {
            usb.close();
            throw new IOException("Could not claim the ADB USB interface");
        }
        UsbAdbSocket socket = new UsbAdbSocket(usb, adbInterface, input, output);
        try {
            AdbCrypto crypto = loadOrCreateKey(context);
            AdbConnection adb = AdbConnection.create(socket, crypto);
            adb.connect();
            return new Session(adb, socket);
        } catch (Exception e) {
            try { socket.close(); } catch (IOException ignored) {}
            throw e;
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

    private static final class Session implements AutoCloseable {
        final AdbConnection connection;
        final UsbAdbSocket socket;
        Session(AdbConnection connection, UsbAdbSocket socket) {
            this.connection = connection; this.socket = socket;
        }
        @Override public void close() {
            try { connection.close(); } catch (IOException ignored) {}
        }
    }
}
