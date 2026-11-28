package dev.t225.downloadmode;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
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
import android.widget.Toast;

import java.util.HashMap;
import java.util.Locale;

public final class MainActivity extends Activity {
    private static final String ACTION_USB_PERMISSION = "dev.t225.downloadmode.USB_PERMISSION";
    private static final int SAMSUNG_VID = 0x04E8;

    private UsbManager usbManager;
    private TextView status;
    private TextView report;
    private Button bootloaderButton;
    private Button rebootButton;
    private UsbDevice adbDevice;
    private BroadcastReceiver permissionReceiver;
    private BroadcastReceiver usbStateReceiver;
    private boolean permissionReceiverRegistered;
    private boolean usbStateReceiverRegistered;
    private volatile boolean commandRunning;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        usbManager = (UsbManager) getSystemService(Context.USB_SERVICE);
        buildUi();
        registerPermissionReceiver();
        registerUsbStateReceiver();
        inspectDevices();
    }

    private void buildUi() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(18), dp(18), dp(28));
        root.setBackgroundColor(0xFFF3F5FA);

        LinearLayout hero = new LinearLayout(this);
        hero.setOrientation(LinearLayout.VERTICAL);
        hero.setPadding(dp(22), dp(24), dp(22), dp(24));
        hero.setBackground(round(0xFF172B4D, 24));
        hero.setElevation(dp(3));
        TextView eyebrow = text("SAMSUNG • USB CONTROL", 11, 0xFFB8C9E8, true);
        eyebrow.setLetterSpacing(0.08f);
        hero.addView(eyebrow);
        TextView title = text("T225 Control Center", 25, Color.WHITE, true);
        LinearLayout.LayoutParams titleParams = params();
        titleParams.topMargin = dp(8);
        hero.addView(title, titleParams);
        TextView subtitle = text("USB diagnostics and ADB actions", 14, 0xFFD4DDF0, false);
        LinearLayout.LayoutParams subtitleParams = params();
        subtitleParams.topMargin = dp(5);
        hero.addView(subtitle, subtitleParams);
        root.addView(hero, params());

        LinearLayout connectionCard = card(root);
        addSectionTitle(connectionCard, "Подключение");
        status = text("Поиск USB-устройств…", 15, 0xFF24324A, true);
        status.setPadding(0, dp(5), 0, dp(12));
        connectionCard.addView(status);
        Button scan = makeButton("Сканировать USB", 0xFFE7ECF5, 0xFF1E3558,
                this::inspectDevices);
        connectionCard.addView(scan, params());
        Button permission = makeButton("Разрешить USB-доступ", 0xFFDCE8FF, 0xFF174A8B,
                this::requestSamsungPermission);
        LinearLayout.LayoutParams permissionParams = params();
        permissionParams.topMargin = dp(8);
        connectionCard.addView(permission, permissionParams);

        LinearLayout actionsCard = card(root);
        addSectionTitle(actionsCard, "Команды ADB");
        TextView actionHint = text(
                "Работает только в обычном Android, когда включена USB-отладка и планшет разрешил этот ключ.",
                13, 0xFF64718A, false);
        actionsCard.addView(actionHint);
        bootloaderButton = makeButton("Перезагрузить в Bootloader", 0xFF245DA8,
                Color.WHITE, () -> confirmReboot("bootloader"));
        bootloaderButton.setEnabled(false);
        bootloaderButton.setAlpha(0.48f);
        LinearLayout.LayoutParams bootParams = params();
        bootParams.topMargin = dp(14);
        actionsCard.addView(bootloaderButton, bootParams);
        rebootButton = makeButton("Обычная перезагрузка", 0xFFE7ECF5,
                0xFF1E3558, () -> confirmReboot("system"));
        rebootButton.setEnabled(false);
        rebootButton.setAlpha(0.48f);
        LinearLayout.LayoutParams rebootParams = params();
        rebootParams.topMargin = dp(9);
        actionsCard.addView(rebootButton, rebootParams);
        TextView safety = text(
                "Команды ограничены перезагрузкой. Приложение не выполняет запись разделов и не прошивает устройство. Bootloader может потребовать ручного выхода обратно в Android.",
                12, 0xFF7B5B2C, false);
        safety.setPadding(dp(12), dp(11), dp(12), dp(11));
        safety.setBackground(round(0xFFFFF1D9, 14));
        LinearLayout.LayoutParams safetyParams = params();
        safetyParams.topMargin = dp(14);
        actionsCard.addView(safety, safetyParams);

        LinearLayout detailsCard = card(root);
        addSectionTitle(detailsCard, "USB-отчёт");
        report = text("Подключите планшет кабелем OTG и нажмите «Сканировать USB».", 12,
                0xFF34425A, false);
        report.setTextIsSelectable(true);
        report.setTypeface(Typeface.MONOSPACE);
        detailsCard.addView(report);

        TextView footer = text("ADB over USB • Samsung VID 04E8", 11, 0xFF8993A5, false);
        footer.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams footerParams = params();
        footerParams.topMargin = dp(18);
        root.addView(footer, footerParams);

        scroll.addView(root);
        setContentView(scroll);
    }

    private LinearLayout card(LinearLayout root) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(18), dp(17), dp(18), dp(18));
        card.setBackground(round(Color.WHITE, 20));
        card.setElevation(dp(2));
        LinearLayout.LayoutParams p = params();
        p.topMargin = dp(13);
        root.addView(card, p);
        return card;
    }

    private void addSectionTitle(LinearLayout parent, String value) {
        TextView heading = text(value, 17, 0xFF1C2A40, true);
        LinearLayout.LayoutParams p = params();
        p.bottomMargin = dp(9);
        parent.addView(heading, p);
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }

    private Button makeButton(String label, int background, int foreground, Runnable action) {
        Button button = new Button(this);
        button.setText(label);
        button.setTextSize(14);
        button.setAllCaps(false);
        button.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        button.setTextColor(foreground);
        button.setMinHeight(dp(48));
        button.setPadding(dp(14), dp(7), dp(14), dp(7));
        button.setBackground(round(background, 15));
        button.setOnClickListener(v -> action.run());
        return button;
    }

    private GradientDrawable round(int color, int radius) {
        GradientDrawable drawable = new GradientDrawable();
        drawable.setColor(color);
        drawable.setCornerRadius(dp(radius));
        return drawable;
    }

    private LinearLayout.LayoutParams params() {
        return new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void registerPermissionReceiver() {
        permissionReceiver = new BroadcastReceiver() {
            @Override public void onReceive(Context context, Intent intent) {
                if (!ACTION_USB_PERMISSION.equals(intent.getAction())) return;
                UsbDevice device = getUsbDeviceExtra(intent);
                boolean granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false);
                if (device != null && granted) {
                    status.setText("USB-доступ разрешён. Проверяю ADB…");
                    inspectDevices();
                } else {
                    status.setText("USB-доступ не разрешён");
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
            @Override public void onReceive(Context context, Intent intent) {
                if (UsbManager.ACTION_USB_DEVICE_ATTACHED.equals(intent.getAction())) {
                    status.setText("USB подключён — сканирую…");
                    inspectDevices();
                } else if (UsbManager.ACTION_USB_DEVICE_DETACHED.equals(intent.getAction())) {
                    status.setText("USB отключён");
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

    @Override protected void onResume() {
        super.onResume();
        if (usbManager != null && status != null) inspectDevices();
    }

    private void inspectDevices() {
        HashMap<String, UsbDevice> devices = usbManager.getDeviceList();
        adbDevice = null;
        if (devices.isEmpty()) {
            status.setText("USB-устройство не обнаружено");
            report.setText("Подключите планшет кабелем с передачей данных через OTG. Можно проверять обычный Android и Download Mode.");
            updateActionButtons();
            return;
        }

        StringBuilder out = new StringBuilder();
        int samsungCount = 0;
        for (UsbDevice device : devices.values()) {
            boolean samsung = device.getVendorId() == SAMSUNG_VID;
            if (samsung) {
                samsungCount++;
                if (hasAdbInterface(device) && adbDevice == null) adbDevice = device;
            }
            out.append(describeDevice(device, usbManager.hasPermission(device)))
                    .append("\n--------------------------------\n");
        }
        status.setText(samsungCount > 0
                ? (adbDevice != null ? "Samsung обнаружен • ADB-интерфейс найден"
                : "Samsung обнаружен • ADB-интерфейс не найден")
                : "USB найден • Samsung не распознан");
        report.setText(out.toString());
        updateActionButtons();
    }

    private void updateActionButtons() {
        boolean ready = adbDevice != null && usbManager.hasPermission(adbDevice) && !commandRunning;
        if (bootloaderButton != null) {
            bootloaderButton.setEnabled(ready);
            bootloaderButton.setAlpha(ready ? 1f : 0.48f);
        }
        if (rebootButton != null) {
            rebootButton.setEnabled(ready);
            rebootButton.setAlpha(ready ? 1f : 0.48f);
        }
    }

    private void requestSamsungPermission() {
        HashMap<String, UsbDevice> devices = usbManager.getDeviceList();
        for (UsbDevice device : devices.values()) {
            if (device.getVendorId() == SAMSUNG_VID) {
                if (usbManager.hasPermission(device)) {
                    status.setText("USB-доступ уже разрешён");
                    inspectDevices();
                    return;
                }
                Intent intent = new Intent(ACTION_USB_PERMISSION);
                intent.setPackage(getPackageName());
                int flags = PendingIntent.FLAG_UPDATE_CURRENT;
                if (Build.VERSION.SDK_INT >= 31) flags |= PendingIntent.FLAG_MUTABLE;
                PendingIntent pending = PendingIntent.getBroadcast(this, 0, intent, flags);
                usbManager.requestPermission(device, pending);
                status.setText("Ожидаю разрешение Android на USB-доступ…");
                return;
            }
        }
        status.setText("Samsung USB-устройство не найдено");
    }

    private boolean hasAdbInterface(UsbDevice device) {
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface intf = device.getInterface(i);
            if (intf.getInterfaceClass() == 0xFF
                    && intf.getInterfaceSubclass() == 0x42
                    && intf.getInterfaceProtocol() == 0x01) {
                boolean in = false;
                boolean out = false;
                for (int j = 0; j < intf.getEndpointCount(); j++) {
                    UsbEndpoint ep = intf.getEndpoint(j);
                    if (ep.getType() != UsbConstants.USB_ENDPOINT_XFER_BULK) continue;
                    if (ep.getDirection() == UsbConstants.USB_DIR_IN) in = true;
                    if (ep.getDirection() == UsbConstants.USB_DIR_OUT) out = true;
                }
                if (in && out) return true;
            }
        }
        return false;
    }

    private void confirmReboot(String destination) {
        boolean bootloader = "bootloader".equals(destination);
        new AlertDialog.Builder(this)
                .setTitle(bootloader ? "Перезагрузить в Bootloader?" : "Перезагрузить планшет?")
                .setMessage(bootloader
                        ? "Планшет выйдет из Android и перейдёт в режим загрузчика/Download Mode. Данные не стираются. Продолжить?"
                        : "Планшет будет перезапущен обычным способом. Продолжить?")
                .setNegativeButton("Отмена", null)
                .setPositiveButton("Перезагрузить", (dialog, which) -> runAdbReboot(destination))
                .show();
    }

    private void runAdbReboot(String destination) {
        if (adbDevice == null || !usbManager.hasPermission(adbDevice)) {
            Toast.makeText(this, "Сначала разрешите USB-доступ", Toast.LENGTH_SHORT).show();
            inspectDevices();
            return;
        }
        commandRunning = true;
        status.setText("Подключаюсь к ADB. Если появится запрос на планшете — подтвердите RSA-ключ…");
        updateActionButtons();
        UsbDevice target = adbDevice;
        new Thread(() -> {
            try {
                String result = UsbAdbController.reboot(this, usbManager, target, destination);
                runOnUiThread(() -> status.setText(
                        "Команда принята ADB. Планшет должен перезагрузиться."));
            } catch (Exception e) {
                String message = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> status.setText("ADB: " + message));
            } finally {
                commandRunning = false;
                runOnUiThread(this::updateActionButtons);
            }
        }, "T225-ADB-Reboot").start();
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
            return "Обычный Android USB: MTP/PTP + ADB. Для команд нужна отдельная RSA-авторизация на планшете.";
        }
        if (mtpPtp) return "Похоже на обычный Android с MTP/PTP; ADB-интерфейс не найден.";
        if (adb) return "ADB-интерфейс найден. Нужны USB-доступ и подтверждение RSA на планшете.";
        if (cdcData) return "Найден CDC data-интерфейс. Download Mode только по этому признаку не подтверждается.";
        return "Samsung USB найден, но режим по интерфейсам не определён.";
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
                "Device: %s\nVID:PID: %04X:%04X\nUSB class: %02X\nInterfaces: %d\nPermission: %s\n",
                device.getDeviceName(), device.getVendorId(), device.getProductId(),
                device.getDeviceClass(), device.getInterfaceCount(),
                permission ? "granted" : "not granted"));
        if (device.getVendorId() == SAMSUNG_VID) {
            out.append("\nMode: ").append(classifySamsungInterfaces(device)).append("\n");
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
                        "  Endpoint %d: %s, type %d, address 0x%02X, max packet %d\n",
                        j, direction, ep.getType(), ep.getAddress(), ep.getMaxPacketSize()));
            }
        }
        return out.toString();
    }

    @Override protected void onDestroy() {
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
