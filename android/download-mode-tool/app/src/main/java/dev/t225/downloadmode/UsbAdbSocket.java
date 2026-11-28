package dev.t225.downloadmode;

import android.hardware.usb.UsbDeviceConnection;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Socket;

/** Bridges the ADB socket-based library to Android USB bulk endpoints. */
final class UsbAdbSocket extends Socket {
    private final UsbDeviceConnection connection;
    private final UsbInterface usbInterface;
    private final UsbEndpoint input;
    private final UsbEndpoint output;
    private volatile boolean closed;

    UsbAdbSocket(UsbDeviceConnection connection, UsbInterface usbInterface,
                 UsbEndpoint input, UsbEndpoint output) {
        this.connection = connection;
        this.usbInterface = usbInterface;
        this.input = input;
        this.output = output;
    }

    @Override public InputStream getInputStream() {
        return new InputStream() {
            @Override public int read() throws IOException {
                byte[] one = new byte[1];
                int count = read(one, 0, 1);
                return count < 0 ? -1 : one[0] & 0xff;
            }

            @Override public int read(byte[] buffer, int offset, int length) throws IOException {
                if (length == 0) return 0;
                while (!closed) {
                    int count = connection.bulkTransfer(input, buffer, offset, length, 1000);
                    if (count >= 0) return count;
                }
                throw new IOException("USB ADB connection closed");
            }
        };
    }

    @Override public OutputStream getOutputStream() {
        return new OutputStream() {
            @Override public void write(int value) throws IOException {
                byte[] one = new byte[] {(byte) value};
                write(one, 0, 1);
            }

            @Override public void write(byte[] buffer, int offset, int length) throws IOException {
                int sent = 0;
                while (sent < length) {
                    if (closed) throw new IOException("USB ADB connection closed");
                    int chunk = Math.min(16384, length - sent);
                    int count = connection.bulkTransfer(output, buffer, offset + sent, chunk, 3000);
                    if (count <= 0) throw new IOException("USB bulk write failed");
                    sent += count;
                }
            }
        };
    }

    @Override public void setTcpNoDelay(boolean on) { /* Not applicable to USB. */ }

    @Override public synchronized void close() throws IOException {
        if (closed) return;
        closed = true;
        try {
            connection.releaseInterface(usbInterface);
        } finally {
            connection.close();
        }
    }
}
