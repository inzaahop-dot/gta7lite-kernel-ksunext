package dev.t225.downloadmode;

import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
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
import android.view.Display;
import android.view.WindowManager;
import android.view.Gravity;
import android.view.View;
import android.view.animation.LinearInterpolator;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import android.text.InputType;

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
    private Button connectButton;
    private Button commandButton;
    private EditText commandInput;
    private TextView commandOutput;
    private TextView fastbootStatus;
    private LinearLayout adbPanel;
    private LinearLayout fastbootPanel;
    private UsbDevice adbDevice;
    private UsbDevice fastbootDevice;
    private UsbDevice odinDevice;
    private TextView odinStatus;
    private Button odinHandshakeButton;
    private Button adbTab;
    private Button themeButton;
    private Button fastbootTab;
    private TextView fastbootIcon;
    private ObjectAnimator fastbootIconAnimator;
    private boolean adbAuthorized;
    private int themeMode;
    private Button tecnoDeviceTab, samsungDeviceTab;
    private LinearLayout displayRatePanel;
    private boolean samsungBranch = true;
    private Button fastbootInfoButton;
    private LinearLayout monitorPanel, logcatPanel, appsPanel, settingsPanel;
    private LinearLayout connectionCard, mainTabs, extraTabs, detailsPanel;
    private Button monitorTab, logcatTab, usbTab, appsTab, settingsTab;
    private TextView monitorOutput, logcatOutput, appsOutput, displayModeOutput;
    private LinearLayout displayRateButtons;
    private Button settingsCornerButton;
    private BroadcastReceiver permissionReceiver;
    private BroadcastReceiver usbStateReceiver;
    private boolean permissionReceiverRegistered;
    private boolean usbStateReceiverRegistered;
    private volatile boolean commandRunning;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        usbManager = (UsbManager) getSystemService(Context.USB_SERVICE);
        themeMode = getPreferences(MODE_PRIVATE).getInt("theme_mode", 0);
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
        root.setBackgroundColor(themedColor(0xFFF3F5FA));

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

        LinearLayout deviceBranch = new LinearLayout(this);
        deviceBranch.setOrientation(LinearLayout.HORIZONTAL);
        deviceBranch.setPadding(0, dp(12), 0, dp(2));
        tecnoDeviceTab = makeButton("TECNO POVA 5", 0xFFE7ECF5, 0xFF1E3558,
                () -> showDeviceBranch(false));
        samsungDeviceTab = makeButton("Samsung Tab A7L", 0xFF245DA8, Color.WHITE,
                () -> showDeviceBranch(true));
        LinearLayout.LayoutParams deviceLeft = new LinearLayout.LayoutParams(0, dp(48), 1f);
        deviceLeft.rightMargin = dp(5);
        deviceBranch.addView(tecnoDeviceTab, deviceLeft);
        LinearLayout.LayoutParams deviceRight = new LinearLayout.LayoutParams(0, dp(48), 1f);
        deviceRight.leftMargin = dp(5);
        deviceBranch.addView(samsungDeviceTab, deviceRight);
        root.addView(deviceBranch, params());

        connectionCard = card(root);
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

        mainTabs = new LinearLayout(this);
        LinearLayout tabs = mainTabs;
        tabs.setOrientation(LinearLayout.HORIZONTAL);
        tabs.setPadding(0, dp(12), 0, 0);
        adbTab = makeButton("ADB", 0xFF245DA8, Color.WHITE, () -> showPanel(true));
        fastbootTab = makeButton("Fastboot / Download", 0xFFE7ECF5, 0xFF1E3558, () -> showPanel(false));
        LinearLayout.LayoutParams tabParams = new LinearLayout.LayoutParams(0, dp(48), 1f);
        tabParams.rightMargin = dp(6);
        tabs.addView(adbTab, tabParams);
        LinearLayout.LayoutParams tabParams2 = new LinearLayout.LayoutParams(0, dp(48), 1f);
        tabParams2.leftMargin = dp(6);
        tabs.addView(fastbootTab, tabParams2);
        root.addView(tabs, params());

        extraTabs = new LinearLayout(this);
        extraTabs.setOrientation(LinearLayout.HORIZONTAL);
        extraTabs.setVisibility(View.GONE);
        settingsTab = makeButton("⚙  ОТДЕЛЬНОЕ МЕНЮ НАСТРОЕК", 0xFFE7ECF5, 0xFF1E3558,
                () -> showExtraPanel(settingsPanel));
        LinearLayout.LayoutParams settingsNavParams = params();
        settingsNavParams.topMargin = dp(7);
        root.addView(settingsTab, settingsNavParams);

        LinearLayout actionsCard = card(root);
        adbPanel = actionsCard;
        addSectionTitle(actionsCard, "Команды ADB");
        TextView actionHint = text(
                "Работает только в обычном Android, когда включена USB-отладка и планшет разрешил этот ключ.",
                13, 0xFF64718A, false);
        actionsCard.addView(actionHint);
        connectButton = makeButton("Подключить ADB / запросить RSA", 0xFF245DA8,
                Color.WHITE, this::connectAdbForAuthorization);
        connectionCard.addView(connectButton, params());
        bootloaderButton = makeButton("Перезагрузить в Samsung Download Mode", 0xFF245DA8,
                Color.WHITE, () -> confirmReboot("download"));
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
        TextView terminalTitle = text("ADB Shell", 15, 0xFF24324A, true);
        LinearLayout.LayoutParams terminalTitleParams = params();
        terminalTitleParams.topMargin = dp(18);
        actionsCard.addView(terminalTitle, terminalTitleParams);
        TextView terminalHint = text("Несколько команд: вводи по одной на строку. Они выполняются последовательно от пользователя shell, без автоматического root. До 20 строк за запуск; команды записи разделов, разблокировки и root-команды блокируются.", 12, 0xFF64718A, false);
        LinearLayout.LayoutParams terminalHintParams = params();
        terminalHintParams.topMargin = dp(5);
        actionsCard.addView(terminalHint, terminalHintParams);
        commandInput = new EditText(this);
        commandInput.setSingleLine(false);
        commandInput.setMinLines(3);
        commandInput.setMaxLines(7);
        commandInput.setGravity(Gravity.TOP | Gravity.START);
        commandInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE
                | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        commandInput.setTextSize(14);
        commandInput.setHint("Команды по одной на строку…");
        commandInput.setPadding(dp(12), dp(10), dp(12), dp(10));
        commandInput.setBackground(round(0xFFF1F4F9, 12));
        LinearLayout.LayoutParams inputParams = params();
        inputParams.topMargin = dp(10);
        actionsCard.addView(commandInput, inputParams);
        commandButton = makeButton("Выполнить команды", 0xFF245DA8, Color.WHITE, this::runAdbShellCommand);
        commandButton.setEnabled(false);
        commandButton.setAlpha(0.48f);
        LinearLayout.LayoutParams commandParams = params();
        commandParams.topMargin = dp(8);
        actionsCard.addView(commandButton, commandParams);
        commandOutput = text("Вывод команды появится здесь.", 12, 0xFFDBE5F5, false);
        commandOutput.setTypeface(Typeface.MONOSPACE);
        commandOutput.setTextIsSelectable(true);
        commandOutput.setPadding(dp(12), dp(12), dp(12), dp(12));
        commandOutput.setBackground(round(0xFF172B4D, 12));
        LinearLayout.LayoutParams outputParams = params();
        outputParams.topMargin = dp(10);
        actionsCard.addView(commandOutput, outputParams);

        LinearLayout fastbootCard = card(root);
        fastbootPanel = fastbootCard;
        fastbootCard.setVisibility(View.GONE);
        LinearLayout fastbootHeader = new LinearLayout(this);
        fastbootHeader.setOrientation(LinearLayout.HORIZONTAL);
        fastbootHeader.setGravity(Gravity.CENTER_VERTICAL);
        fastbootIcon = text("↯", 30, 0xFF245DA8, true);
        fastbootIcon.setGravity(Gravity.CENTER);
        fastbootIcon.setMinWidth(dp(42));
        fastbootHeader.addView(fastbootIcon, new LinearLayout.LayoutParams(dp(42), dp(42)));
        TextView fastbootHeading = text("Fastboot / Samsung Download Mode", 17, 0xFF1C2A40, true);
        LinearLayout.LayoutParams fastbootHeadingParams = params();
        fastbootHeadingParams.leftMargin = dp(8);
        fastbootHeader.addView(fastbootHeading, fastbootHeadingParams);
        fastbootCard.addView(fastbootHeader, params());
        fastbootIconAnimator = ObjectAnimator.ofFloat(fastbootIcon, "rotation", 0f, 360f);
        fastbootIconAnimator.setDuration(1800);
        fastbootIconAnimator.setRepeatCount(ValueAnimator.INFINITE);
        fastbootIconAnimator.setInterpolator(new LinearInterpolator());
        TextView fastbootInfo = text("Fastboot — отдельный протокол. SM-T225 обычно не предоставляет Fastboot-интерфейс: надпись «Entering fastboot menu» сама по себе его не подтверждает. Samsung Download Mode High Speed использует протокол Odin/Loke, а не ADB и не Fastboot.", 13, 0xFF34425A, false);
        fastbootCard.addView(fastbootInfo);

        addSectionTitle(fastbootCard, "Быстрые действия");
        TextView actionDescription = text(
                "Кнопки выполняют только доступные операции. Переход в Download Mode запускается из обычного Android через ADB; после перезагрузки ADB отключится.",
                12, 0xFF64718A, false);
        fastbootCard.addView(actionDescription);
        Button enterDownloadTile = makeButton("↧  Войти в Samsung Download Mode",
                0xFF245DA8, Color.WHITE, () -> confirmReboot("download"));
        LinearLayout.LayoutParams enterDownloadParams = params();
        enterDownloadParams.topMargin = dp(10);
        fastbootCard.addView(enterDownloadTile, enterDownloadParams);
        Button scanUsbTile = makeButton("⌕  Обновить USB-состояние",
                0xFFE7ECF5, 0xFF1E3558, this::inspectDevices);
        LinearLayout.LayoutParams scanUsbParams = params();
        scanUsbParams.topMargin = dp(8);
        fastbootCard.addView(scanUsbTile, scanUsbParams);
        Button inspectOdinTile = makeButton("▤  Проверить Odin/Loke USB-интерфейс",
                0xFFE7ECF5, 0xFF1E3558, this::runOdinDiagnostics);
        LinearLayout.LayoutParams inspectOdinParams = params();
        inspectOdinParams.topMargin = dp(8);
        fastbootCard.addView(inspectOdinTile, inspectOdinParams);

        odinHandshakeButton = makeButton("⇄  Проверить ODIN → LOKE handshake",
                0xFF245DA8, Color.WHITE, this::confirmOdinHandshake);
        odinHandshakeButton.setEnabled(false);
        odinHandshakeButton.setAlpha(0.48f);
        LinearLayout.LayoutParams handshakeParams = params();
        handshakeParams.topMargin = dp(8);
        fastbootCard.addView(odinHandshakeButton, handshakeParams);

        fastbootInfoButton = makeButton("Получить Fastboot getvar", 0xFF245DA8, Color.WHITE, this::runFastbootInfo);
        fastbootInfoButton.setEnabled(false);
        fastbootInfoButton.setAlpha(0.48f);
        LinearLayout.LayoutParams fbInfoParams = params();
        fbInfoParams.topMargin = dp(10);
        fastbootCard.addView(fastbootInfoButton, fbInfoParams);
        fastbootStatus = text("Режим будет определён после USB-сканирования.", 12, 0xFF64718A, false);
        LinearLayout.LayoutParams fbStatusParams = params();
        fbStatusParams.topMargin = dp(10);
        fastbootCard.addView(fastbootStatus, fbStatusParams);
        odinStatus = text("Ожидаю Samsung USB. Покажу все интерфейсы и endpoints без отправки команд.", 12, 0xFF64718A, false);
        LinearLayout.LayoutParams odinStatusParams = params();
        odinStatusParams.topMargin = dp(8);
        fastbootCard.addView(odinStatus, odinStatusParams);
        Button fastbootScan = makeButton("Проверить Fastboot / Download Mode", 0xFFE7ECF5, 0xFF1E3558, this::inspectDevices);
        LinearLayout.LayoutParams fbScanParams = params();
        fbScanParams.topMargin = dp(10);
        fastbootCard.addView(fastbootScan, fbScanParams);

        TextView safety = text(
                "Прошивка, разблокировка и запись разделов пока не добавлены. Это диагностический интерфейс: обнаружение USB-интерфейса ещё не означает, что протокол полностью поддержан.",
                12, 0xFF7B5B2C, false);
        safety.setPadding(dp(12), dp(11), dp(12), dp(11));
        safety.setBackground(round(0xFFFFF1D9, 14));
        LinearLayout.LayoutParams safetyParams = params();
        safetyParams.topMargin = dp(14);
        fastbootCard.addView(safety, safetyParams);

        detailsPanel = card(root);
        LinearLayout detailsCard = detailsPanel;
        addSectionTitle(detailsCard, "USB-отчёт");
        report = text("Подключите планшет кабелем OTG и нажмите «Сканировать USB».", 12,
                0xFF34425A, false);
        report.setTextIsSelectable(true);
        report.setTypeface(Typeface.MONOSPACE);
        detailsCard.addView(report);

        monitorPanel = card(root);
        monitorPanel.setVisibility(View.GONE);
        addSectionTitle(monitorPanel, "Мониторинг планшета");
        monitorPanel.addView(text("Показатели запрашиваются через ADB от пользователя shell. Это снимок состояния, не фоновый мониторинг.", 12, 0xFF64718A, false));
        Button refreshMonitor = makeButton("Обновить показатели", 0xFF245DA8, Color.WHITE, this::loadMonitor);
        LinearLayout.LayoutParams rm = params(); rm.topMargin = dp(10); monitorPanel.addView(refreshMonitor, rm);
        monitorOutput = text("Нажми «Обновить показатели», когда ADB подключён.", 12, 0xFFDBE5F5, false);
        monitorOutput.setTypeface(Typeface.MONOSPACE); monitorOutput.setTextIsSelectable(true);
        monitorOutput.setPadding(dp(12), dp(12), dp(12), dp(12)); monitorOutput.setBackground(round(0xFF172B4D, 12));
        LinearLayout.LayoutParams mo = params(); mo.topMargin = dp(10); monitorPanel.addView(monitorOutput, mo);
        logcatPanel = card(root);
        logcatPanel.setVisibility(View.GONE);
        addSectionTitle(logcatPanel, "Системный журнал Logcat");
        logcatPanel.addView(text("Последние 300 строк, доступных ADB shell. Логи могут содержать личные данные — не публикуй их целиком.", 12, 0xFF64718A, false));
        Button refreshLogcat = makeButton("Получить последние 300 строк", 0xFF245DA8, Color.WHITE, this::loadLogcat);
        LinearLayout.LayoutParams rl = params(); rl.topMargin = dp(10); logcatPanel.addView(refreshLogcat, rl);
        logcatOutput = text("Ожидаю запрос Logcat…", 11, 0xFFDBE5F5, false);
        logcatOutput.setTypeface(Typeface.MONOSPACE); logcatOutput.setTextIsSelectable(true);
        logcatOutput.setPadding(dp(12), dp(12), dp(12), dp(12)); logcatOutput.setBackground(round(0xFF172B4D, 12));
        LinearLayout.LayoutParams lo = params(); lo.topMargin = dp(10); logcatPanel.addView(logcatOutput, lo);

        appsPanel = card(root);
        appsPanel.setVisibility(View.GONE);
        addSectionTitle(appsPanel, "Менеджер приложений");
        appsPanel.addView(text("Список пользовательских приложений. Удаление и очистка данных не добавлены.", 12, 0xFF64718A, false));
        Button refreshApps = makeButton("Сканировать приложения", 0xFF245DA8, Color.WHITE, this::loadApps);
        LinearLayout.LayoutParams ra = params(); ra.topMargin = dp(10); appsPanel.addView(refreshApps, ra);
        appsOutput = text("Нажми сканировать после подключения ADB.", 12, 0xFFDBE5F5, false);
        appsOutput.setTypeface(Typeface.MONOSPACE); appsOutput.setTextIsSelectable(true);
        appsOutput.setPadding(dp(12), dp(12), dp(12), dp(12)); appsOutput.setBackground(round(0xFF172B4D, 12));
        LinearLayout.LayoutParams ao = params(); ao.topMargin = dp(10); appsPanel.addView(appsOutput, ao);

        settingsPanel = card(root);
        settingsPanel.setVisibility(View.GONE);
        addSectionTitle(settingsPanel, "⚙ Настройки приложения");
        settingsPanel.addView(text("Внешний вид и дополнительные инструменты собраны здесь.", 13, 0xFF64718A, false));
        addSectionTitle(settingsPanel, "Темы оформления");
        String[] themeNames = new String[] {"Светлая", "Тёмная", "Midnight", "Ocean", "AMOLED"};
        for (int i = 0; i < themeNames.length; i++) {
            final int selectedTheme = i;
            Button themeChoice = makeButton((themeMode == i ? "✓  " : "") + themeNames[i],
                    0xFFE7ECF5, 0xFF1E3558, () -> {
                        getPreferences(MODE_PRIVATE).edit().putInt("theme_mode", selectedTheme).apply();
                        recreate();
                    });
            LinearLayout.LayoutParams tp = params(); tp.topMargin = dp(6);
            settingsPanel.addView(themeChoice, tp);
        }
        addSectionTitle(settingsPanel, "Функции и инструменты");
        settingsPanel.addView(text("Открывай нужный инструмент прямо отсюда.", 12, 0xFF64718A, false));
        Button settingsRefreshRate = makeButton("↻  Частота экрана TECNO (60 / 90 / 120 Гц)", 0xFFE7ECF5, 0xFF1E3558,
                () -> showExtraPanel(displayRatePanel));
        LinearLayout.LayoutParams sr = params(); sr.topMargin = dp(8); settingsPanel.addView(settingsRefreshRate, sr);
        Button settingsMonitor = makeButton("◉  Мониторинг устройства", 0xFFE7ECF5, 0xFF1E3558,
                () -> showExtraPanel(monitorPanel));
        LinearLayout.LayoutParams sm = params(); sm.topMargin = dp(8); settingsPanel.addView(settingsMonitor, sm);
        Button settingsApps = makeButton("▦  Приложения", 0xFFE7ECF5, 0xFF1E3558,
                () -> showExtraPanel(appsPanel));
        LinearLayout.LayoutParams sa = params(); sa.topMargin = dp(8); settingsPanel.addView(settingsApps, sa);
        Button settingsLogs = makeButton("▤  Системный журнал Logcat", 0xFFE7ECF5, 0xFF1E3558,
                () -> showExtraPanel(logcatPanel));
        LinearLayout.LayoutParams sl = params(); sl.topMargin = dp(8); settingsPanel.addView(settingsLogs, sl);
        addSectionTitle(settingsPanel, "Информация и ограничения");
        settingsPanel.addView(text("Версия 0.4.2 • обновлённая навигация и темы\nTECNO POVA 5 — устройство, на котором запущено приложение.\nSamsung Tab A7L — USB-устройство для ADB и Download Mode.\nADB: обычный shell, без автоматического root.\nПрошивка, PIT, разблокировка и запись разделов не поддерживаются.", 12, 0xFF64718A, false));
        Button backSettings = makeButton("← Вернуться к функциям", 0xFF245DA8, Color.WHITE,
                () -> showPanel(true));
        LinearLayout.LayoutParams backParams = params(); backParams.topMargin = dp(18);
        settingsPanel.addView(backSettings, backParams);

        displayRatePanel = card(root);
        displayRatePanel.setVisibility(View.GONE);
        addSectionTitle(displayRatePanel, "Частота экрана TECNO POVA 5");
        displayRatePanel.addView(text("Отдельная функция для экрана телефона. Здесь отображаются режимы, которые Android реально сообщает как поддерживаемые. Запрос 120 Гц действует только для окна этого приложения и не заставляет игры работать в 120 FPS.", 12, 0xFF64718A, false));
        Button checkDisplay = makeButton("Обновить режимы экрана", 0xFF245DA8, Color.WHITE, this::checkDisplayModes);
        LinearLayout.LayoutParams cd = params(); cd.topMargin = dp(8); displayRatePanel.addView(checkDisplay, cd);
        displayRateButtons = new LinearLayout(this);
        displayRateButtons.setOrientation(LinearLayout.HORIZONTAL);
        displayRateButtons.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams drb = params(); drb.topMargin = dp(8); displayRatePanel.addView(displayRateButtons, drb);
        displayModeOutput = text("Режим экрана ещё не проверен.", 12, 0xFFDBE5F5, false);
        displayModeOutput.setTypeface(Typeface.MONOSPACE);
        displayModeOutput.setPadding(dp(12), dp(12), dp(12), dp(12));
        displayModeOutput.setBackground(round(0xFF172B4D, 12));
        LinearLayout.LayoutParams dmo = params(); dmo.topMargin = dp(8); displayRatePanel.addView(displayModeOutput, dmo);
        checkDisplayModes();

        TextView footer = text("ADB over USB • Samsung VID 04E8", 11, 0xFF8993A5, false);
        footer.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams footerParams = params();
        footerParams.topMargin = dp(18);
        root.addView(footer, footerParams);

        scroll.addView(root);
        setContentView(scroll);
    }

    private void setNavState(Button button, boolean active) {
        if (button == null) return;
        button.setBackground(round(active ? 0xFF245DA8 : 0xFFE7ECF5, 15));
        button.setTextColor(themedColor(active ? Color.WHITE : 0xFF1E3558));
        button.setAlpha(active ? 1f : 0.82f);
    }

    private void clearNavState() {
        setNavState(adbTab, false); setNavState(fastbootTab, false);
        setNavState(monitorTab, false); setNavState(logcatTab, false);
        setNavState(usbTab, false); setNavState(appsTab, false);
        setNavState(settingsTab, false);
    }

    private void showDeviceBranch(boolean samsung) {
        samsungBranch = samsung;
        if (samsung) showPanel(true);
        else showExtraPanel(displayRatePanel);
        setNavState(tecnoDeviceTab, !samsung);
        setNavState(samsungDeviceTab, samsung);
    }

    private void showExtraPanel(LinearLayout selected) {
        if (selected == displayRatePanel) {
            if (connectionCard != null) connectionCard.setVisibility(View.GONE);
            if (mainTabs != null) mainTabs.setVisibility(View.GONE);
            if (extraTabs != null) extraTabs.setVisibility(View.GONE);
            if (detailsPanel != null) detailsPanel.setVisibility(View.GONE);
            if (settingsTab != null) settingsTab.setVisibility(View.VISIBLE);
            if (adbPanel != null) adbPanel.setVisibility(View.GONE);
            if (fastbootPanel != null) fastbootPanel.setVisibility(View.GONE);
            if (monitorPanel != null) monitorPanel.setVisibility(View.GONE);
            if (logcatPanel != null) logcatPanel.setVisibility(View.GONE);
            if (appsPanel != null) appsPanel.setVisibility(View.GONE);
            if (settingsPanel != null) settingsPanel.setVisibility(View.GONE);
            displayRatePanel.setVisibility(View.VISIBLE);
            clearNavState();
            setNavState(tecnoDeviceTab, true);
            if (fastbootIconAnimator != null) fastbootIconAnimator.cancel();
            return;
        }
        if (selected == settingsPanel) {
            if (connectionCard != null) connectionCard.setVisibility(View.GONE);
            if (mainTabs != null) mainTabs.setVisibility(View.GONE);
            if (extraTabs != null) extraTabs.setVisibility(View.GONE);
            if (settingsTab != null) settingsTab.setVisibility(View.GONE);
            if (adbPanel != null) adbPanel.setVisibility(View.GONE);
            if (fastbootPanel != null) fastbootPanel.setVisibility(View.GONE);
            if (detailsPanel != null) detailsPanel.setVisibility(View.GONE);
            if (monitorPanel != null) monitorPanel.setVisibility(View.GONE);
            if (logcatPanel != null) logcatPanel.setVisibility(View.GONE);
            if (appsPanel != null) appsPanel.setVisibility(View.GONE);
            if (displayRatePanel != null) displayRatePanel.setVisibility(View.GONE);
            settingsPanel.setVisibility(View.VISIBLE);
            clearNavState(); setNavState(settingsTab, true);
            if (fastbootIconAnimator != null) fastbootIconAnimator.cancel();
            return;
        }
        samsungBranch = true;
        setNavState(tecnoDeviceTab, false);
        setNavState(samsungDeviceTab, true);
        if (connectionCard != null) connectionCard.setVisibility(View.VISIBLE);
        if (mainTabs != null) mainTabs.setVisibility(View.VISIBLE);
        if (extraTabs != null) extraTabs.setVisibility(View.VISIBLE);
        if (settingsTab != null) settingsTab.setVisibility(View.VISIBLE);
        if (detailsPanel != null) detailsPanel.setVisibility(View.VISIBLE);
        if (displayRatePanel != null) displayRatePanel.setVisibility(displayRatePanel == selected ? View.VISIBLE : View.GONE);
        if (adbPanel != null) adbPanel.setVisibility(View.GONE);
        if (fastbootPanel != null) fastbootPanel.setVisibility(View.GONE);
        if (monitorPanel != null) monitorPanel.setVisibility(monitorPanel == selected ? View.VISIBLE : View.GONE);
        if (logcatPanel != null) logcatPanel.setVisibility(logcatPanel == selected ? View.VISIBLE : View.GONE);
        if (appsPanel != null) appsPanel.setVisibility(appsPanel == selected ? View.VISIBLE : View.GONE);
        if (settingsPanel != null) settingsPanel.setVisibility(View.GONE);
        clearNavState();
        setNavState(monitorTab, selected == monitorPanel);
        setNavState(logcatTab, selected == logcatPanel);
        setNavState(appsTab, selected == appsPanel);
        if (fastbootIconAnimator != null) fastbootIconAnimator.cancel();
    }

    private void showPanel(boolean showAdb) {
        samsungBranch = true;
        setNavState(tecnoDeviceTab, false);
        setNavState(samsungDeviceTab, true);
        if (connectionCard != null) connectionCard.setVisibility(View.VISIBLE);
        if (mainTabs != null) mainTabs.setVisibility(View.VISIBLE);
        if (extraTabs != null) extraTabs.setVisibility(View.VISIBLE);
        if (settingsTab != null) settingsTab.setVisibility(View.VISIBLE);
        if (detailsPanel != null) detailsPanel.setVisibility(View.VISIBLE);
        if (monitorPanel != null) monitorPanel.setVisibility(View.GONE);
        if (logcatPanel != null) logcatPanel.setVisibility(View.GONE);
        if (appsPanel != null) appsPanel.setVisibility(View.GONE);
        if (displayRatePanel != null) displayRatePanel.setVisibility(View.GONE);
        if (settingsPanel != null) settingsPanel.setVisibility(View.GONE);
        clearNavState();
        setNavState(adbTab, showAdb);
        setNavState(fastbootTab, !showAdb);
        setNavState(usbTab, !showAdb);
        View incoming = showAdb ? adbPanel : fastbootPanel;
        View outgoing = showAdb ? fastbootPanel : adbPanel;
        if (incoming == null || outgoing == null) return;
        if (fastbootIconAnimator != null) {
            if (showAdb) fastbootIconAnimator.cancel();
            else if (!fastbootIconAnimator.isStarted()) fastbootIconAnimator.start();
        }
        if (incoming.getVisibility() == View.VISIBLE) return;
        outgoing.animate().cancel();
        incoming.animate().cancel();
        outgoing.animate().alpha(0f).translationY(-dp(6)).setDuration(110).withEndAction(() -> {
            outgoing.setVisibility(View.GONE);
            incoming.setAlpha(0f);
            incoming.setTranslationY(dp(8));
            incoming.setVisibility(View.VISIBLE);
            incoming.animate().alpha(1f).translationY(0f).setDuration(190).start();
        }).start();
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
        view.setTextColor(themedColor(color));
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }

    private Button makeButton(String label, int background, int foreground, Runnable action) {
        Button button = new Button(this);
        button.setText(label);
        button.setTextSize(14);
        button.setAllCaps(false);
        button.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        button.setTextColor(themedColor(foreground));
        button.setMinHeight(dp(48));
        button.setPadding(dp(14), dp(7), dp(14), dp(7));
        button.setBackground(round(background, 15));
        button.setOnClickListener(v -> action.run());
        return button;
    }

    private int themedColor(int color) {
        if (themeMode == 0) return color;
        switch (color) {
            case 0xFFF3F5FA:
                return themeMode == 1 ? 0xFF0E1622 : themeMode == 2 ? 0xFF080B12 :
                        themeMode == 3 ? 0xFF071B24 : 0xFF000000;
            case 0xFFE7ECF5:
                return themeMode == 1 ? 0xFF29384B : themeMode == 2 ? 0xFF1A2232 :
                        themeMode == 3 ? 0xFF153541 : 0xFF111111;
            case 0xFFDCE8FF:
                return themeMode == 1 ? 0xFF243B5A : themeMode == 2 ? 0xFF1B2A46 :
                        themeMode == 3 ? 0xFF174653 : 0xFF101A2A;
            case 0xFFF1F4F9:
                return themeMode == 1 ? 0xFF111C2B : themeMode == 2 ? 0xFF0E1420 :
                        themeMode == 3 ? 0xFF0D2731 : 0xFF050505;
            case 0xFFFFF1D9:
                return themeMode == 1 ? 0xFF382F22 : themeMode == 2 ? 0xFF302719 :
                        themeMode == 3 ? 0xFF26352A : 0xFF211A10;
            case 0xFF172B4D:
                return themeMode == 1 ? 0xFF080F19 : themeMode == 2 ? 0xFF05070C :
                        themeMode == 3 ? 0xFF06151C : 0xFF000000;
            case 0xFF24324A: return 0xFFE7EDF7;
            case 0xFF1C2A40: return 0xFFE2EAF6;
            case 0xFF34425A: return 0xFFC3D0E2;
            case 0xFF64718A: return 0xFFA4B3C8;
            case 0xFF8993A5: return 0xFF8292A8;
            case 0xFF1E3558: return 0xFFDCE7F7;
            case 0xFF245DA8: return themeMode == 3 ? 0xFF36A7C8 : 0xFF4B83CE;
            case 0xFF7B5B2C: return 0xFFE5C98F;
            default: return color;
        }
    }

    private GradientDrawable round(int color, int radius) {
        GradientDrawable drawable = new GradientDrawable();
        // White is a surface here, never a text color.
        int surface = color == Color.WHITE && themeMode != 0
                ? (themeMode == 1 ? 0xFF192536 : themeMode == 2 ? 0xFF111722 :
                themeMode == 3 ? 0xFF102B35 : 0xFF080808) : themedColor(color);
        drawable.setColor(surface);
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
                    adbAuthorized = false;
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
        fastbootDevice = null;
        odinDevice = null;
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
            if (hasFastbootInterface(device) && fastbootDevice == null) fastbootDevice = device;
            if (isSamsungDownloadCandidate(device) && odinDevice == null) odinDevice = device;
            out.append(describeDevice(device, usbManager.hasPermission(device)))
                    .append("\n--------------------------------\n");
        }
        status.setText(samsungCount > 0
                ? (adbDevice != null ? "Samsung обнаружен • ADB-интерфейс найден"
                : "Samsung обнаружен • ADB-интерфейс не найден")
                : "USB найден • Samsung не распознан");
        report.setText(out.toString());
        if (fastbootStatus != null) fastbootStatus.setText(classifySpecialModes(devices));
        updateActionButtons();
    }

    private void updateActionButtons() {
        boolean ready = adbDevice != null && usbManager.hasPermission(adbDevice) && !commandRunning;
        if (connectButton != null) {
            connectButton.setEnabled(ready);
            connectButton.setAlpha(ready ? 1f : 0.48f);
        }
        if (commandButton != null) {
            commandButton.setEnabled(ready);
            commandButton.setAlpha(ready ? 1f : 0.48f);
        }
        if (fastbootInfoButton != null) {
            boolean fbReady = fastbootDevice != null && usbManager.hasPermission(fastbootDevice) && !commandRunning;
            fastbootInfoButton.setEnabled(fbReady);
            fastbootInfoButton.setAlpha(fbReady ? 1f : 0.48f);
        }
        if (odinHandshakeButton != null) {
            boolean odinReady = odinDevice != null && odinDevice.getProductId() == 0x685D
                    && usbManager.hasPermission(odinDevice) && !commandRunning;
            odinHandshakeButton.setEnabled(odinReady);
            odinHandshakeButton.setAlpha(odinReady ? 1f : 0.48f);
        }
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
            if (device.getVendorId() == SAMSUNG_VID || hasFastbootInterface(device)) {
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

    private boolean isSamsungDownloadCandidate(UsbDevice device) {
        // Do not whitelist product IDs: Samsung Download Mode PID can vary by model/bootloader.
        // Any Samsung device without the normal ADB interface remains visible for descriptor inspection.
        return device.getVendorId() == SAMSUNG_VID && !hasAdbInterface(device);
    }

    private boolean isKnownDownloadPid(int pid) {
        return pid == 0x685D || pid == 0x6601 || pid == 0x68C3 || pid == 0x68C0
                || pid == 0x6877 || pid == 0xE004 || pid == 0x68EF || pid == 0x4EEE || pid == 0x4EEF;
    }

    private boolean hasFastbootInterface(UsbDevice device) {
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            UsbInterface intf = device.getInterface(i);
            if (intf.getInterfaceClass() == 0xFF && intf.getInterfaceSubclass() == 0x42
                    && intf.getInterfaceProtocol() == 0x03 && hasBulkInAndOut(intf)) return true;
        }
        return false;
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

    private String classifySpecialModes(HashMap<String, UsbDevice> devices) {
        boolean fastboot = false;
        boolean samsungOther = false;
        boolean samsungAdb = false;
        for (UsbDevice device : devices.values()) {
            for (int i = 0; i < device.getInterfaceCount(); i++) {
                UsbInterface intf = device.getInterface(i);
                if (intf.getInterfaceClass() == 0xFF && intf.getInterfaceSubclass() == 0x42
                        && intf.getInterfaceProtocol() == 0x03 && hasBulkInAndOut(intf)) fastboot = true;
                if (device.getVendorId() == SAMSUNG_VID) {
                    if (intf.getInterfaceClass() == 0xFF && intf.getInterfaceSubclass() == 0x42
                            && intf.getInterfaceProtocol() == 0x01) samsungAdb = true;
                    else if (hasBulkInAndOut(intf)) samsungOther = true;
                }
            }
        }
        if (fastboot) return "Fastboot USB-интерфейс обнаружен. Протокол найден, но команды записи/прошивки не предоставляются.";
        for (UsbDevice device : devices.values()) {
            if (isSamsungDownloadCandidate(device)) return String.format(Locale.US,
                    "Samsung USB-кандидат %04X:%04X без ADB. Download Mode ещё не подтверждён: смотри USB-отчёт и endpoints.",
                    device.getVendorId(), device.getProductId());
        }
        if (samsungAdb) return "Обычный Android с ADB. Это не Download Mode.";
        if (samsungOther) return "Samsung USB-интерфейс без ADB обнаружен. Возможен Download Mode, но Odin/Loke пока не подтверждён.";
        return "Fastboot-интерфейс не найден. Для Samsung Download Mode нужен отдельный протокол Odin/Loke.";
    }

    private void confirmOdinHandshake() {
        if (odinDevice == null || odinDevice.getProductId() != 0x685D) {
            odinStatus.setText("Нужен обнаруженный Samsung USB ID 04E8:685D.");
            return;
        }
        if (!usbManager.hasPermission(odinDevice)) {
            odinStatus.setText("Сначала разреши приложению USB-доступ.");
            return;
        }
        new AlertDialog.Builder(this)
                .setTitle("Проверить Odin/Loke handshake?")
                .setMessage("Приложение отправит только 4 байта «ODIN» и проверит ответ «LOKE». "
                        + "Другие команды, запрос PIT, передача файлов и операции с разделами не выполняются.")
                .setNegativeButton("Отмена", null)
                .setPositiveButton("Проверить", (dialog, which) -> runOdinHandshake())
                .show();
    }

    private void runOdinHandshake() {
        if (odinDevice == null || commandRunning) return;
        if (!usbManager.hasPermission(odinDevice)) {
            odinStatus.setText("USB-доступ отсутствует. Разреши его и повтори.");
            return;
        }
        commandRunning = true;
        updateActionButtons();
        odinStatus.setText("Проверяю начальный обмен ODIN → LOKE. Другие команды не отправляются…");
        UsbDevice target = odinDevice;
        new Thread(() -> {
            try {
                String result = OdinUsbController.handshake(usbManager, target);
                runOnUiThread(() -> {
                    odinStatus.setText(result);
                    report.setText(describeDevice(target, usbManager.hasPermission(target))
                            + "\n\nРезультат handshake:\n" + result);
                    status.setText("Проверка Odin/Loke завершена");
                });
            } catch (Exception e) {
                String message = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> odinStatus.setText("Odin/Loke handshake: " + message
                        + "\nПроверь, что планшет остаётся в Download Mode и USB не отключился."));
            } finally {
                commandRunning = false;
                runOnUiThread(this::updateActionButtons);
            }
        }, "T225-Odin-Loke-Probe").start();
    }

    private void runOdinDiagnostics() {
        if (odinDevice == null) {
            odinStatus.setText("Samsung USB-устройство не найдено. Проверь OTG и кабель с передачей данных.");
            inspectDevices();
            return;
        }
        if (!usbManager.hasPermission(odinDevice)) {
            odinStatus.setText("Нажми «Разрешить USB-доступ» и подтверди запрос Android.");
            return;
        }
        if (commandRunning) return;
        commandRunning = true;
        updateActionButtons();
        odinStatus.setText("Проверяю USB-интерфейс CDC и возможность открыть его. Команды и данные не отправляются…");
        UsbDevice target = odinDevice;
        new Thread(() -> {
            try {
                String result = OdinUsbController.inspect(usbManager, target);
                runOnUiThread(() -> {
                    odinStatus.setText(result);
                    report.setText(describeDevice(target, usbManager.hasPermission(target))
                            + "\n\nРезультат проверки:\n" + result);
                    status.setText("USB-проверка Samsung завершена");
                });
            } catch (Exception e) {
                String message = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> odinStatus.setText("USB-проверка: " + message));
            } finally {
                commandRunning = false;
                runOnUiThread(this::updateActionButtons);
            }
        }, "T225-Odin-USB-Inspect").start();
    }

    private void runFastbootInfo() {
        if (fastbootDevice == null || !usbManager.hasPermission(fastbootDevice)) {
            fastbootStatus.setText("Сначала разреши USB-доступ для Fastboot-устройства.");
            return;
        }
        commandRunning = true;
        updateActionButtons();
        fastbootStatus.setText("Запрашиваю только getvar:version/product/unlocked…");
        UsbDevice target = fastbootDevice;
        new Thread(() -> {
            try {
                String result = FastbootUsbController.getInfo(usbManager, target);
                runOnUiThread(() -> fastbootStatus.setText(result));
            } catch (Exception e) {
                String message = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> fastbootStatus.setText("Fastboot: " + message));
            } finally {
                commandRunning = false;
                runOnUiThread(this::updateActionButtons);
            }
        }, "T225-Fastboot-Info").start();
    }

    private void runReadOnlyFeature(String label, String command, TextView target) {
        if (adbDevice == null || !usbManager.hasPermission(adbDevice)) {
            target.setText("Нет ADB-подключения. Подключи планшет в обычном Android, разреши USB-доступ и подтверди RSA-запрос.");
            return;
        }
        if (commandRunning) { target.setText("Другая операция уже выполняется. Подожди завершения."); return; }
        commandRunning = true; updateActionButtons(); target.setText(label + "…");
        UsbDevice device = adbDevice;
        new Thread(() -> {
            try {
                String result = UsbAdbController.shell(this, usbManager, device, command);
                runOnUiThread(() -> target.setText(result == null || result.trim().isEmpty() ? "(пустой ответ)" : result));
            } catch (Exception e) {
                String msg = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> target.setText("Ошибка ADB: " + msg));
            } finally { commandRunning = false; runOnUiThread(this::updateActionButtons); }
        }, "T225-" + label.replace(' ', '-')).start();
    }

    private void checkDisplayModes() {
        if (displayModeOutput == null) return;
        try {
            Display display = getWindowManager().getDefaultDisplay();
            Display.Mode current = display.getMode();
            Display.Mode[] modes = display.getSupportedModes();
            StringBuilder out = new StringBuilder();
            out.append("Текущая частота: ").append(String.format(Locale.US, "%.1f Гц", display.getRefreshRate()));
            if (current != null) {
                out.append("\nАктивный режим: ").append(current.getPhysicalWidth()).append("×")
                        .append(current.getPhysicalHeight()).append(" / ")
                        .append(String.format(Locale.US, "%.1f Гц", current.getRefreshRate()));
            }
            out.append("\nДоступные режимы:");
            float max = 0f;
            for (Display.Mode mode : modes) {
                float hz = mode.getRefreshRate();
                max = Math.max(max, hz);
                out.append("\n• ").append(mode.getPhysicalWidth()).append("×")
                        .append(mode.getPhysicalHeight()).append(" — ")
                        .append(String.format(Locale.US, "%.1f Гц", hz));
            }
            out.append("\nМаксимум дисплея: ").append(String.format(Locale.US, "%.1f Гц", max));
            if (max < 90f) {
                out.append("\n90/120 Гц: не обнаружены среди режимов панели.");
            } else {
                out.append("\nМожно запросить режим 90/120 Гц для окна этого приложения.");
            }
            displayModeOutput.setText(out.toString());
            rebuildDisplayRateButtons(modes);
        } catch (Exception e) {
            displayModeOutput.setText("Не удалось прочитать режимы дисплея: " + e.getMessage());
        }
    }

    private void rebuildDisplayRateButtons(Display.Mode[] modes) {
        if (displayRateButtons == null) return;
        displayRateButtons.removeAllViews();
        int[] targets = new int[] {60, 90, 120};
        for (int target : targets) {
            Display.Mode match = null;
            for (Display.Mode mode : modes) {
                if (Math.round(mode.getRefreshRate()) == target) {
                    if (match == null || Math.abs(mode.getRefreshRate() - target) <
                            Math.abs(match.getRefreshRate() - target)) match = mode;
                }
            }
            if (match != null) {
                final int modeId = match.getModeId();
                Button choice = makeButton(target + " Гц", 0xFFE7ECF5, 0xFF1E3558,
                        () -> requestDisplayMode(modeId, target));
                LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(0,
                        dp(44), 1f);
                cp.rightMargin = dp(6);
                displayRateButtons.addView(choice, cp);
            }
        }
        Button automatic = makeButton("Авто", 0xFFE7ECF5, 0xFF1E3558,
                () -> requestDisplayMode(0, 0));
        LinearLayout.LayoutParams ap = new LinearLayout.LayoutParams(0, dp(44), 1f);
        displayRateButtons.addView(automatic, ap);
        if (displayRateButtons.getChildCount() == 1) {
            automatic.setText("Сбросить");
        }
    }

    private void requestDisplayMode(int modeId, int hz) {
        try {
            WindowManager.LayoutParams attrs = getWindow().getAttributes();
            attrs.preferredDisplayModeId = modeId;
            getWindow().setAttributes(attrs);
            Toast.makeText(this, modeId == 0 ? "Запрошен автоматический режим" :
                    "Для приложения запрошено " + hz + " Гц", Toast.LENGTH_SHORT).show();
            displayModeOutput.postDelayed(this::checkDisplayModes, 350);
        } catch (Exception e) {
            Toast.makeText(this, "Не удалось запросить режим: " + e.getMessage(),
                    Toast.LENGTH_LONG).show();
        }
    }

    private void loadMonitor() {
        runReadOnlyFeature("Сбор показателей",
                "echo '=== MEMORY ==='; cat /proc/meminfo | head -n 12; echo '\n=== BATTERY ==='; dumpsys battery; echo '\n=== CPU ==='; dumpsys cpuinfo | head -n 18; echo '\n=== STORAGE ==='; df -h /data",
                monitorOutput);
    }

    private void loadLogcat() {
        runReadOnlyFeature("Чтение Logcat", "logcat -d -t 300 -v time", logcatOutput);
    }

    private void loadApps() {
        runReadOnlyFeature("Сканирование пакетов", "pm list packages -3", appsOutput);
    }

    private void connectAdbForAuthorization() {
        runAdbTask("Подключаю ADB. Подтверди RSA-запрос на планшете, если он появится…",
                () -> {
                    UsbAdbController.authenticate(this, usbManager, adbDevice);
                    adbAuthorized = true;
                    return "ADB handshake завершён. Если RSA-запрос появился на планшете, ключ теперь авторизован.";
                });
    }

    private interface AdbTask { String run() throws Exception; }

    private void runAdbTask(String initial, AdbTask task) {
        if (adbDevice == null || !usbManager.hasPermission(adbDevice)) {
            status.setText("Сначала разреши USB-доступ Android");
            return;
        }
        commandRunning = true;
        status.setText(initial);
        updateActionButtons();
        new Thread(() -> {
            try {
                String result = task.run();
                runOnUiThread(() -> {
                    status.setText(result);
                    if (commandOutput != null && initial.startsWith("Выполняю")) commandOutput.setText(result);
                });
            } catch (Exception e) {
                String message = e.getMessage() == null ? e.getClass().getSimpleName() : e.getMessage();
                runOnUiThread(() -> status.setText("ADB: " + message));
            } finally {
                commandRunning = false;
                runOnUiThread(this::updateActionButtons);
            }
        }, "T225-ADB-Task").start();
    }

    private void runAdbShellCommand() {
        String raw = commandInput.getText().toString().trim();
        if (raw.isEmpty()) {
            commandInput.setError("Введите хотя бы одну команду");
            return;
        }
        if (raw.length() > 4096) {
            commandInput.setError("Максимум 4096 символов на пакет");
            return;
        }
        String[] lines = raw.split("\\r?\n");
        java.util.ArrayList<String> commands = new java.util.ArrayList<>();
        for (String line : lines) {
            String command = line.trim();
            if (command.isEmpty() || command.startsWith("#")) continue;
            if (command.startsWith("adb shell ")) command = command.substring("adb shell ".length()).trim();
            else if (command.startsWith("shell ")) command = command.substring("shell ".length()).trim();
            else if (command.startsWith("adb ")) {
                commandOutput.setText("Строка не поддерживается: " + command
                        + "\nВ этом поле вводятся shell-команды, а не команды adb-клиента.");
                return;
            }
            if (command.equals("adb devices") || command.equals("adb devices -l")
                    || command.equals("devices") || command.equals("adb get-state")
                    || command.equals("get-state")) {
                commandOutput.setText("Служебные команды списка устройств выполняются отдельно, не внутри пакета.");
                return;
            }
            if (command.isEmpty()) continue;
            if (command.length() > 1024) {
                commandInput.setError("Одна команда не должна превышать 1024 символа");
                return;
            }
            if (isBlockedShellCommand(command)) {
                commandOutput.setText("Пакет остановлен: обнаружена команда, способная изменить загрузку, "
                        + "разделы, системные настройки или данные. Заблокированная строка: " + command);
                return;
            }
            commands.add(command);
        }
        if (commands.isEmpty()) {
            commandInput.setError("Нет команд для выполнения");
            return;
        }
        if (commands.size() > 20) {
            commandInput.setError("Максимум 20 команд за один запуск");
            return;
        }
        final java.util.ArrayList<String> batch = commands;
        commandOutput.setText("Подготовлено команд: " + batch.size() + "\nВыполнение…");
        runAdbTask("Выполняю пакет из " + batch.size() + " команд…",
                () -> {
                    StringBuilder all = new StringBuilder();
                    for (int i = 0; i < batch.size(); i++) {
                        String cmd = batch.get(i);
                        String result = UsbAdbController.shell(this, usbManager, adbDevice, cmd);
                        all.append("$ ").append(cmd).append("\n")
                                .append(result).append("\n");
                        if (i + 1 < batch.size()) all.append("\n");
                    }
                    adbAuthorized = true;
                    return all.toString().trim();
                });
    }

    private boolean isBlockedShellCommand(String command) {
        String c = command.toLowerCase(Locale.ROOT);
        String[] blocked = {
                " su", "su ", "dd ", "reboot", "flash", "fastboot", "odin",
                "mke2fs", "mkfs", "wipe", "format", "unlock", "locksettings",
                "setprop", "resetprop", "restorecon", "chcon", "mount ", "umount",
                " blockdev", "parted", "sgdisk", "fdisk", "tune2fs", "fsck",
                "rm -", "rm ", "mv ", "cp ", "pm clear", "pm uninstall",
                "install ", "push ", "pull ", "chmod ", "chown ",
                "/dev/block", "sysrq", "recovery --"
        };
        String padded = " " + c;
        for (String token : blocked) {
            if (padded.contains(token)) return true;
        }
        return c.startsWith("su") || c.startsWith("dd") || c.startsWith("reboot");
    }

    private String localAdbDevices() {
        if (adbDevice == null) return "List of devices attached\n\n";
        String serial;
        try {
            serial = adbDevice.getSerialNumber();
        } catch (RuntimeException e) {
            serial = null;
        }
        if (serial == null || serial.trim().isEmpty()) serial = adbDevice.getDeviceName();
        return "List of devices attached\n" + serial + "\t" + (adbAuthorized ? "device" : "unauthorized") + "\n";
    }

    private void confirmReboot(String destination) {
        boolean downloadMode = "download".equals(destination);
        new AlertDialog.Builder(this)
                .setTitle(downloadMode ? "Перезагрузить в Samsung Download Mode?" : "Перезагрузить планшет?")
                .setMessage(downloadMode
                        ? "Будет отправлена стандартная ADB-команда reboot download для входа в Samsung Download Mode. Данные не стираются. Продолжить?"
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
            if (isKnownDownloadPid(device.getProductId())) out.append("Samsung Download PID match: yes (Odin/Loke candidate)\n");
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
