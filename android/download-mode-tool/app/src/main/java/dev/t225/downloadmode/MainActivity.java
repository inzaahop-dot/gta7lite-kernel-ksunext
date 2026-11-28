package dev.t225.downloadmode;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbEndpoint;
import android.hardware.usb.UsbInterface;
import android.hardware.usb.UsbManager;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.HashMap;
import java.util.Locale;

public final class MainActivity extends Activity {
    private static final String ACTION_USB_PERMISSION =
            "dev.t225.downloadmode.USB_PERMISSION";
    private static final int SAMSUNG_VID = 0x04E8;

    private UsbManager usbManager;
    private LinearLayout content;
    private TextView status;
    private TextView report;
    private BroadcastReceiver permissionReceiver;
    private boolean receiverRegistered;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        usbManager = (UsbManager) getSystemService(Context.USB_SERVICE);
        buildUi();
        registerPermissionReceiver();
        inspectDevices();
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(20), dp(24), dp(20), dp(24));
        root.setBackgroundColor(0xFFF4F6FA);

        TextView title = new TextView(this);
        title.setText("T225 Download Mode Tool");
        title.setTextSize(24);
        title.setTextColor(0xFF172033);
        title.setGravity(Gravity.START);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("USB diagnostics for Samsung Download Mode");
        subtitle.setTextSize(14);
        subtitle.setTextColor(0xFF586174);
        LinearLayout.LayoutParams subParams = params();
        subParams.bottomMargin = dp(18);
        root.addView(subtitle, subParams);

        status = new TextView(this);
        status.setText("Waiting for USB device…");
        status.setTextSize(16);
        status.setTextColor(0xFF172033);
        root.addView(status, params());

        Button scan = new Button(this);
        scan.setText("Scan USB");
        scan.setOnClickListener(v -> inspectDevices());
        root.addView(scan, params());

        Button permission = new Button(this);
        permission.setText("Request USB access");
        permission.setOnClickListener(v -> requestSamsungPermission());
        root.addView(permission, params());

        report = new TextView(this);
        report.setTextSize(13);
        report.setTextColor(0xFF273247);
        report.setTextIsSelectable(true);
        LinearLayout.LayoutParams reportParams = params();
        reportParams.topMargin = dp(16);
        root.addView(report, reportParams);

        TextView safety = new TextView(this);
        safety.setText("READ-ONLY MODE\nThis build only detects the USB device and inspects descriptors. It does not send Odin commands, read or write partitions, or flash firmware.");
        safety.setTextSize(13);
        safety.setTextColor(0xFF8A3B16);
        safety.setPadding(dp(12), dp(12), dp(12), dp(12));
        safety.setBackgroundColor(0xFFFFEEDC);
        LinearLayout.LayoutParams safetyParams = params();
        safetyParams.topMargin = dp(20);
        root.addView(safety, safetyParams);

        scroll.addView(root);
        setContentView(scroll);
    }

    private void registerPermissionReceiver() {
        permissionReceiver = new BroadcastReceiver() {
            @Override
            public void onReceive(Context context, Intent intent) {
                if (!ACTION_USB_PERMISSION.equals(intent.getAction())) return;
                UsbDevice device = getUsbDeviceExtra(intent);
                boolean granted = intent.getBooleanExtra(
                        UsbManager.EXTRA_PERMISSION_GRANTED, false);
                if (device != null && granted) {
                    status.setText("USB permission granted");
                    report.setText(describeDevice(device, true));
                } else {
                    status.setText("USB permission not granted");
                    inspectDevices();
                }
            }
        };

        IntentFilter filter = new IntentFilter(ACTION_USB_PERMISSION);
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(permissionReceiver, filter, Context.RECEIVER_NOT_EXPORTED);
        } else {
            registerReceiver(permissionReceiver, filter);
        }
        receiverRegistered = true;
    }

    private UsbDevice getUsbDeviceExtra(Intent intent) {
        if (Build.VERSION.SDK_INT >= 33) {
            return intent.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice.class);
        }
        //noinspection deprecation
        return intent.getParcelableExtra(UsbManager.EXTRA_DEVICE);
    }

    private void inspectDevices() {
        HashMap<String, UsbDevice> devices = usbManager.getDeviceList();
        if (devices.isEmpty()) {
            status.setText("No USB device detected");
            report.setText("Connect the SM-T225 in Download Mode using a data-capable USB cable and OTG host connection, then tap Scan USB.");
            return;
        }

        StringBuilder out = new StringBuilder();
        int samsungCount = 0;
        for (UsbDevice device : devices.values()) {
            boolean samsung = device.getVendorId() == SAMSUNG_VID;
            if (samsung) samsungCount++;
            out.append(describeDevice(device, usbManager.hasPermission(device)))
                    .append("\n------------------------------\n");
        }
        status.setText(samsungCount > 0
                ? "Samsung USB device detected"
                : "USB device detected (not identified as Samsung)");
        report.setText(out.toString());
    }

    private void requestSamsungPermission() {
        HashMap<String, UsbDevice> devices = usbManager.getDeviceList();
        for (UsbDevice device : devices.values()) {
            if (device.getVendorId() == SAMSUNG_VID) {
                if (usbManager.hasPermission(device)) {
                    status.setText("USB permission already granted");
                    report.setText(describeDevice(device, true));
                    return;
                }
                Intent intent = new Intent(ACTION_USB_PERMISSION);
                intent.setPackage(getPackageName());
                int flags = PendingIntent.FLAG_UPDATE_CURRENT;
                if (Build.VERSION.SDK_INT >= 31) flags |= PendingIntent.FLAG_MUTABLE;
                PendingIntent pending = PendingIntent.getBroadcast(
                        this, 0, intent, flags);
                usbManager.requestPermission(device, pending);
                status.setText("Waiting for Android USB permission dialog…");
                return;
            }
        }
        status.setText("Samsung USB device not found");
        report.setText("No attached device with Samsung vendor ID 04E8 was found. Check OTG, cable, and Download Mode.");
    }

    private String describeDevice(UsbDevice device, boolean permission) {
        StringBuilder out = new StringBuilder();
        out.append(String.format(Locale.US,
                "Device: %s\nVID:PID: %04X:%04X\nUSB device class: %02X\nSubclass: %02X\nProtocol: %02X\nInterfaces: %d\nPermission: %s\n",
                device.getDeviceName(), device.getVendorId(), device.getProductId(),
                device.getDeviceClass(), device.getDeviceSubclass(),
                device.getDeviceProtocol(), device.getInterfaceCount(),
                permission ? "granted" : "not granted"));
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface intf = device.getInterface(i);
            out.append(String.format(Locale.US,
                    "\nInterface %d — class %02X, subclass %02X, protocol %02X, endpoints %d\n",
                    i, intf.getInterfaceClass(), intf.getInterfaceSubclass(),
                    intf.getInterfaceProtocol(), intf.getEndpointCount()));
            for (int j = 0; j < intf.getEndpointCount(); j++) {
                UsbEndpoint ep = intf.getEndpoint(j);
                String direction = ep.getDirection() == UsbConstants.USB_DIR_IN ? "IN" : "OUT";
                String type = endpointType(ep.getType());
                out.append(String.format(Locale.US,
                        "  Endpoint %d: %s, %s, address 0x%02X, max packet %d\n",
                        j, direction, type, ep.getAddress(), ep.getMaxPacketSize()));
            }
        }
        if (device.getVendorId() == SAMSUNG_VID) {
            out.append("\nSamsung vendor ID matched (04E8). Download Mode identity is not yet confirmed; PID and interface layout must be checked against the actual SM-T225.");
        } else {
            out.append("\nThis is not currently identified as a Samsung USB device.");
        }
        return out.toString();
    }

    private String endpointType(int type) {
        switch (type) {
            case UsbConstants.USB_ENDPOINT_XFER_BULK: return "BULK";
            case UsbConstants.USB_ENDPOINT_XFER_INT: return "INTERRUPT";
            case UsbConstants.USB_ENDPOINT_XFER_ISOC: return "ISOCHRONOUS";
            case UsbConstants.USB_ENDPOINT_XFER_CONTROL: return "CONTROL";
            default: return "UNKNOWN";
        }
    }

    private LinearLayout.LayoutParams params() {
        return new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onDestroy() {
        if (receiverRegistered) {
            unregisterReceiver(permissionReceiver);
            receiverRegistered = false;
        }
        super.onDestroy();
    }
}
