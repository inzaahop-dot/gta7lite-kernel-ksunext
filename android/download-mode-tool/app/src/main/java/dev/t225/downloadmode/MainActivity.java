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
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.HashMap;
import java.util.Locale;

public final class MainActivity extends Activity {
    private static final String ACTION_USB_PERMISSION = "dev.t225.downloadmode.USB_PERMISSION";
    private static final int SAMSUNG_VID = 0x04E8;

    private UsbManager usbManager;
    private TextView status;
    private TextView report;
    private BroadcastReceiver permissionReceiver;
    private BroadcastReceiver usbStateReceiver;
    private boolean permissionReceiverRegistered;
    private boolean usbStateReceiverRegistered;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        usbManager = (UsbManager) getSystemService(Context.USB_SERVICE);
        buildUi();
        registerPermissionReceiver();
        registerUsbStateReceiver();
        inspectDevices();
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(20), dp(24), dp(20), dp(24));
        root.setBackgroundColor(0xFFF4F6FA);

        TextView title = new TextView(this);
        title.setText("T225 USB Diagnostic Tool");
        title.setTextSize(24);
        title.setTextColor(0xFF172033);
        title.setGravity(Gravity.START);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("Samsung Download Mode and normal Android USB detection");
        subtitle.setTextSize(14);
        subtitle.setTextColor(0xFF586174);
        LinearLayout.LayoutParams subParams = params();
        subParams.bottomMargin = dp(18);
        root.addView(subtitle, subParams);

        status = new TextView(this);
        status.setText("Scanning USB…");
        status.setTextSize(16);
        status.setTextColor(0xFF172033);
        root.addView(status, params());

        Button scan = new Button(this);
        scan.setText("Scan / check tablet");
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
        safety.setText("READ-ONLY MODE\nThe app detects USB devices and reads their descriptors only. It does not execute ADB commands, send Odin commands, read or write partitions, or flash firmware.");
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
                boolean granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false);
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
        permissionReceiverRegistered = true;
    }

    private void registerUsbStateReceiver() {
        usbStateReceiver = new BroadcastReceiver() {
            @Override
            public void onReceive(Context context, Intent intent) {
                String action = intent.getAction();
                if (UsbManager.ACTION_USB_DEVICE_ATTACHED.equals(action)) {
                    status.setText("USB device connected — checking…");
                    inspectDevices();
                } else if (UsbManager.ACTION_USB_DEVICE_DETACHED.equals(action)) {
                    status.setText("USB device disconnected");
                    inspectDevices();
                }
            }
        };
        IntentFilter filter = new IntentFilter();
        filter.addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED);
        filter.addAction(UsbManager.ACTION_USB_DEVICE_DETACHED);
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(usbStateReceiver, filter, Context.RECEIVER_NOT_EXPORTED);
        } else {
            registerReceiver(usbStateReceiver, filter);
        }
        usbStateReceiverRegistered = true;
    }

    private UsbDevice getUsbDeviceExtra(Intent intent) {
        if (Build.VERSION.SDK_INT >= 33) {
            return intent.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice.class);
        }
        //noinspection deprecation
        return intent.getParcelableExtra(UsbManager.EXTRA_DEVICE);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (usbManager != null && status != null) inspectDevices();
    }

    private void inspectDevices() {
        HashMap<String, UsbDevice> devices = usbManager.getDeviceList();
        if (devices.isEmpty()) {
            status.setText("No USB device detected");
            report.setText("Connect the tablet with a data-capable USB cable and OTG host connection. The tablet can be in normal Android or Download Mode. Then tap Scan / check tablet.");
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
                ? "Samsung USB device detected — mode analysis below"
                : "USB device detected — not identified as Samsung");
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
                PendingIntent pending = PendingIntent.getBroadcast(this, 0, intent, flags);
                usbManager.requestPermission(device, pending);
                status.setText("Waiting for Android USB permission dialog…");
                return;
            }
        }
        status.setText("Samsung USB device not found");
        report.setText("No attached device with Samsung vendor ID 04E8 was found. Check OTG, cable, and the tablet's USB mode.");
    }

    private String classifySamsungInterfaces(UsbDevice device) {
        boolean mtpPtp = false;
        boolean adb = false;
        boolean cdcData = false;
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface intf = device.getInterface(i);
            int cls = intf.getInterfaceClass();
            int sub = intf.getInterfaceSubclass();
            int proto = intf.getInterfaceProtocol();
            if (cls == 0x06 && sub == 0x01) mtpPtp = true;
            if (cls == 0xFF && sub == 0x42 && proto == 0x01) adb = true;
            if (cls == 0x0A && hasBulkInAndOut(intf)) cdcData = true;
        }

        if (mtpPtp && adb) {
            return "Likely normal Android USB mode: MTP/PTP and ADB interfaces are present. ADB still requires separate debugging authorization; this app does not run ADB commands.";
        }
        if (mtpPtp) {
            return "Likely normal Android file-transfer mode: MTP/PTP interface detected. This is a strong indication that Android is booted, but USB descriptors alone are not absolute proof.";
        }
        if (adb) {
            return "ADB interface detected. Android USB debugging appears enabled; this app only identifies the interface and does not connect to the ADB service.";
        }
        if (cdcData) {
            return "Samsung device with a CDC data interface and bulk endpoints. This may be a service/download interface, but Download Mode is not confirmed from this descriptor alone.";
        }
        return "Samsung USB device detected, but its mode is not identified from the available interfaces. VID/PID and descriptors are shown below.";
    }

    private boolean hasBulkInAndOut(UsbInterface intf) {
        boolean in = false;
        boolean out = false;
        for (int i = 0; i < intf.getEndpointCount(); i++) {
            UsbEndpoint ep = intf.getEndpoint(i);
            if (ep.getType() == UsbConstants.USB_ENDPOINT_XFER_BULK) {
                if (ep.getDirection() == UsbConstants.USB_DIR_IN) in = true;
                if (ep.getDirection() == UsbConstants.USB_DIR_OUT) out = true;
            }
        }
        return in && out;
    }

    private String describeDevice(UsbDevice device, boolean permission) {
        StringBuilder out = new StringBuilder();
        out.append(String.format(Locale.US,
                "Device: %s\nVID:PID: %04X:%04X\nUSB device class: %02X\nSubclass: %02X\nProtocol: %02X\nInterfaces: %d\nPermission: %s\n",
                device.getDeviceName(), device.getVendorId(), device.getProductId(),
                device.getDeviceClass(), device.getDeviceSubclass(), device.getDeviceProtocol(),
                device.getInterfaceCount(), permission ? "granted" : "not granted"));

        if (device.getVendorId() == SAMSUNG_VID) {
            out.append("\nMode check: ").append(classifySamsungInterfaces(device)).append("\n");
        } else {
            out.append("\nMode check: non-Samsung USB device; Samsung mode classification was not applied.\n");
        }

        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface intf = device.getInterface(i);
            out.append(String.format(Locale.US,
                    "\nInterface %d — class %02X, subclass %02X, protocol %02X, endpoints %d\n",
                    i, intf.getInterfaceClass(), intf.getInterfaceSubclass(),
                    intf.getInterfaceProtocol(), intf.getEndpointCount()));
            for (int j = 0; j < intf.getEndpointCount(); j++) {
                UsbEndpoint ep = intf.getEndpoint(j);
                String direction = ep.getDirection() == UsbConstants.USB_DIR_IN ? "IN" : "OUT";
                out.append(String.format(Locale.US,
                        "  Endpoint %d: %s, %s, address 0x%02X, max packet %d\n",
                        j, direction, endpointType(ep.getType()), ep.getAddress(),
                        ep.getMaxPacketSize()));
            }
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
        if (permissionReceiverRegistered) {
            unregisterReceiver(permissionReceiver);
            permissionReceiverRegistered = false;
        }
        if (usbStateReceiverRegistered) {
            unregisterReceiver(usbStateReceiver);
            usbStateReceiverRegistered = false;
        }
        super.onDestroy();
    }
}
