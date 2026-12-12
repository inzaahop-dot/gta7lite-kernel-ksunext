# C99 — Оставшиеся вопросы совместимости KernelSU Next

Дата: 2026-12-12  
Устройство: Samsung Galaxy Tab A7 Lite SM-T225 / gta7lite / MT6765 / T225XXSBEYE4  
Ядро: Samsung Linux 4.19.191  
KernelSU Next: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`  
Область: read-only проверка workflow, сохранённых build evidence, закреплённого upstream и доступного Samsung 4.19 reference mirror. Kernel source, defconfig и workflow не менялись; сборки, релизы и действия на устройстве не выполнялись.

## Резюме C98

C98 зафиксировал KernelSU Next на commit `e5f5ec9…`, `CONFIG_KSU_MANUAL_HOOK=y` и отсутствие Kprobes hook mode. В сохранённом build evidence выбран legacy seccomp path через `put_seccomp_filter()`; проектный workflow удаляет upstream-блок, который иначе добавлял бы `filter_count`. Сборка — это patched source tree, не чистый upstream. Runtime на планшете не проверен, поэтому C98 не разрешал установку.

C99 уточняет прежнее общее подозрение о compat-покрытии: общие пути `execve`, `read` и `faccessat` выглядят покрытыми на уровне syscall-маршрутизации; семейство 32-битных path-stat syscall покрыто неполно. Точное содержимое `fs/stat.c` и таблицы syscall из собранного T225 source snapshot отдельно не архивировано, поэтому различаю подтверждённый пробел в логике интеграции и неподтверждённое runtime-последствие.

## Происхождение исходников и граница доказательств

Workflow скачивает Samsung OSRC SM-T220 base и T225 BEYE4 delta, проверяет их SHA-256 и извлекает оба в одну source tree: [workflow, строки 107–133](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L107-L133). В workflow закреплены SHA-256 base `5bed82eb…` и delta `a4597bf6…`. Архив delta проверен в рамках C99; его tar содержит только `arch/arm64/boot/dts/...` и `arch/arm64/configs/gta7lite*`, а README предписывает сначала распаковать T220XXSAEYE4 kernel source, затем применить T225XXSBEYE4 delta.

В C99 не распаковывался 243-MB T220 base archive. Поэтому line-level проверки Samsung `fs/stat.c`, `fs/exec.c`, `fs/open.c`, `fs/read_write.c`, `arch/arm64/include/asm/unistd32.h`, `include/linux/sched.h` и `include/linux/seccomp.h` ниже, если явно не сказано иначе, относятся к публичному reference mirror `gta7lite/android_kernel_samsung_ot8@4497b689` — это структурный Samsung 4.19 ориентир, **не** точный T225XXSBEYE4 source snapshot. Подменять им точный архив нельзя.

KernelSU Next pin и проектные модификации сверены по [workflow](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L828-L915). Существующий PR #55 остаётся draft/open и не смержен: [PR #55](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/pull/55).

## Таблица проверки

| Вопрос | Проверка и доказательство | Результат |
|---|---|---|
| Предусловие compat ABI | В стоковом конфиге `CONFIG_COMPAT=y` (`T225-stock-config.txt:L439`, [config](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/T225-stock-config.txt#L439)). | **Подтверждено конфигурацией**; это делает compat call paths релевантными, но не означает, что все они hooked. |
| 32-bit `execve` / `execveat` | Workflow помещает manual hook в общий `do_execveat_common` и прямо заявляет охват native, compat `execve` и `execveat` ([L1021–1037](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L1021-L1037)). В Samsung 4.19 reference `compat_do_execve()` и `compat_do_execveat()` вызывают этот общий helper (`fs/exec.c:L1930–1958`, [source](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/fs/exec.c#L1930-L1958)). KernelSU извлекает compat argv через `argv.is_compat` (`kernel/runtime/ksud_integration.c:L185–204`, [source](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/runtime/ksud_integration.c#L185-L204)); `void *` адаптер намеренно передаёт `struct user_arg_ptr` (`kernel/core/init.c:L34–45`, [source](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/core/init.c#L34-L45)). | **Вероятно покрыто структурно.** C98-подозрение о самом `void *` cast не подтверждено как дефект: upstream документирует этот адаптер. Точное тело target call site и runtime не проверены. |
| 32-bit `read` | Интеграция вставляет обработчик перед `ksys_read()` внутри `SYSCALL_DEFINE3(read)` ([workflow L1058–1069](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L1058-L1069)). В reference ARM64 AArch32 syscall table `__NR_read` направлен на `sys_read` (`unistd32.h:L30–31`, [source](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/include/asm/unistd32.h#L30-L31)). | **Вероятно покрыто структурно** для прямого compat syscall; доказательств конкретного target patched file или runtime нет. |
| 32-bit `faccessat` | Интеграция модифицирует публичный `SYSCALL_DEFINE3(faccessat)`, не внутренние вызовы `do_faccessat()` ([workflow L1039–1056](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L1039-L1056)). Reference ARM64 таблица направляет AArch32 `__NR_faccessat` на `sys_faccessat` (`unistd32.h:L692–693`, ссылка выше). | **Вероятно покрыто структурно** для этого syscall wrapper. Внутренние вызовы helper и отдельный `access()` намеренно не покрываются. |
| `fstat64` | Workflow условно распознаёт только `SYSCALL_DEFINE2(fstat64)` и вставляет return handler после успешного `cp_new_stat64()` ([L1086–1104](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L1086-L1104)). Reference Samsung ARM64 source имеет именно такую форму `fstat64` (`fs/stat.c:L497–506`, [source](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/fs/stat.c#L497-L506)); AArch32 `__NR_fstat64` mapped to `sys_fstat64` (`unistd32.h:L418–419`). Сам handler есть в pinned KernelSU (`ksud_integration.c:L1024–1034`, [source](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/runtime/ksud_integration.c#L1024-L1034)). | **Условно подтверждено для reference source; не подтверждено для точного T225 patched file.** Наличие фактической вставки в archived build отдельно не записано. |
| Остальные compat stat syscall | Manual integration редактирует `newfstatat`, `newfstat`/`fstat` и условный `fstat64`, но не `stat64`, `lstat64` или `fstatat64` (workflow L1071–1104). В reference таблице AArch32 `stat64`, `lstat64`, `fstat64`, `fstatat64` идут на `sys_stat64`, `sys_lstat64`, `sys_fstat64`, `sys_fstatat64` (`unistd32.h:L414–419, L678–679`). Reference `fs/stat.c` определяет path-based `stat64/lstat64/fstatat64` (`L460–519`, ссылка выше). | **Подтверждён пробел в текущей логике hook-интеграции; точное наличие/маршрутизация в архивном T225 tree требует прямой проверки.** Особенно `stat64`, `lstat64`, `fstatat64` не получают path rewrite от `ksu_handle_stat`. Это не доказывает runtime failure, но не позволяет заявить полное compat stat coverage. |
| Samsung-specific macros | Upstream Kbuild задаёт `SAMSUNG_UH_DRIVER_EXIST`, если `kernel/cred.c` содержит `CONFIG_KDP_CRED` (L373–375), и `SAMSUNG_SELINUX_PORTING`, если `security/selinux/avc.c` содержит `SEC_SELINUX_PORTING_COMMON` (L377–379): [pinned Kbuild](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/Kbuild#L373-L379). В dry-run Build #346/#349 этих `-D` флагов нет; нет также прямой записи о результатах grep по точным файлам. | **Подтверждено только, что в сохранённой компиляции Samsung defines не включены.** Наличие маркеров и фактические `#ifdef` в exact T225 source остаются неизвестными; C98 правильно оставил это открытым. |
| Manager API / версии | Зафиксированный target — KernelSU Next Stable 3.4.2 build `33355`, UAPI 5; это содержимое `ksu-uapi-compatibility.txt` в run evidence. Pinned upstream header объявляет UAPI 6 (`uapi/supercall.h:L11–14`), а workflow строго меняет его на 5 и проверяет семантику `EVENT_SERVICES` (L838–863). Dry-run сообщает kernel `KSU_VERSION=33327`, tag `v3.4.0-legacy` ([dry-run L103–120](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/docs/build-reports/run-47666649017/ksu-kbuild-dry-run.txt#L103-L120)). | **Расхождение номеров 33327/33355 подтверждено; несовместимость не подтверждена.** UAPI 5 согласован с заявленным manager target, но нет анализа точного APK-кода или runtime handshake, который доказывал бы приём/отказ по kernel version code. |
| `struct seccomp` / `task_struct` | Workflow проверяет наличие legacy `put_seccomp_filter()` и удаляет upstream-инъекцию `filter_count` до Kbuild parsing (L876–900). Поздняя assertion требует отсутствие поля при наличии legacy API (L1474–1478). Backport evidence сохраняет SHA-256 `include/linux/seccomp.h`, но не исходный diff. | **Legacy seccomp branch подтверждён для Build #346 baseline; field injection там не ожидается.** Прямого DWARF/`pahole` сравнения exact `task_struct`/`seccomp` нет. CRC parity не является полным доказательством структуры. |

## Kconfig и необходимые backports

- Pinned Kconfig делает manual mode отдельным от dynamic hook choice: choice зависит от `KSU && !KSU_MANUAL_HOOK`; upstream предупреждает не включать Kprobes mode ниже 5.10 (`kernel/Kconfig:L43–62`). Evidence содержит `CONFIG_KSU=y` и `CONFIG_KSU_MANUAL_HOOK=y`; наличие `CONFIG_KPROBES=y` в stock конфиге само по себе не выбирает Kprobes для KernelSU.
- Записанный dry-run выбирает Manual mode (строка 109). В нём присутствуют `KSU_OPTIONAL_KERNEL_READ`, `KSU_OPTIONAL_KERNEL_WRITE`, `KSU_HAS_PATH_UMOUNT`, `KSU_COMPAT_HAS_CURRENT_SID`, `KSU_COMPAT_USE_SELINUX_STATE`; отсутствуют `SAMSUNG_*`, `KSU_OPTIONAL_SECCOMP_FILTER_RELEASE`, `KSU_OPTIONAL_STRNCPY`, `KSU_HAS_PATH_MOUNT`, `KSU_COMPAT_HAS_EXPORTED_POLICY_RWLOCK` и `KSU_COMPAT_HAS_BACKPORTED_CPUS_PTR`. Это следует из извлечённых `-D` аргументов строки 120 dry-run; отсутствие флага показывает выбранную ветвь, но не доказывает поведение на устройстве.
- Upstream Kbuild добавляет отсутствующие `can_umount/path_umount` (`kernel/Kbuild:L230–266`); сохранённый dry-run показывает вставку функций и `KSU_HAS_PATH_UMOUNT` (строки 110–112, 120). Для Samsung SELinux accessor helpers Kbuild выполняет условные замены/добавления (`L276–324`), dry-run фиксирует шесть таких изменений (строки 113–118), а `ksu-compatibility-backports.txt` содержит hashes получившихся файлов.
- Ветка `kernel_read/kernel_write` выбрана по присутствующим `-DKSU_OPTIONAL_KERNEL_READ/WRITE`; в Kbuild probes находятся около L342–350. Отсутствие `KSU_OPTIONAL_STRNCPY` означает, что использовалась совместимая fallback-ветвь для старого ядра, а не наличие API `strncpy_from_user_nofault`.
- **Missing dependency:** незакрытых Kconfig dependencies для записанного manual-hook compile evidence не выявлено. Незакрыты именно доказательства compat call-site и exact-source/runtime поведения.

## Подтверждённые проблемы и неподтверждённые предположения

### Подтверждено

1. Workflow не вставляет path hook в `stat64`, `lstat64` и `fstatat64`; вставляет лишь `newfstatat` и условные fd-stat result handlers. Это конкретное ограничение поддерживаемых manual-hook call sites. Reference ARM64 таблица Samsung 4.19 показывает, почему оно может затрагивать 32-bit ABI.
2. `KSU_VERSION=33327` и manager build `33355` — разные числа. UAPI mismatch при этом не показан: workflow целенаправленно переводит driver UAPI 6→5 и валидирует `EVENT_SERVICES`.
3. Сборка не использует чистый upstream: минимум UAPI 6→5, preinit default off и seccomp injection block removal указаны в workflow L838–900.
4. Нет runtime доказательства работы KernelSU, менеджера, SELinux policy или compat syscall поведения на SM-T225.

### Не подтверждено

- Что именно `stat64/lstat64/fstatat64` вызывает приложение на этой прошивке, и что отсутствие hook ломает конкретную функцию manager/sucompat.
- Что exact T225 source tree содержит те же определения/таблицу syscall, что reference mirror. T225 delta содержит только DTS/config files; базовый kernel source всё равно нужно извлечь и сверить.
- Что manager build 33355 отвергнет kernel version 33327. Нужен APK/API-level тест или точный source predicate; арифметическая разница не доказывает отказ.
- Полное совпадение `task_struct` layout: нет прямого сравнения debug types; только workflow seccomp assertion и symbol CRC evidence из предыдущих аудитов.
- Samsung source-level состояние `CONFIG_KDP_CRED` и `SEC_SELINUX_PORTING_COMMON` в exact T225 архиве.

## Риски для SM-T225 и следующие проверки

Риск для ARM32 userspace — неполная подмена пути `/system/bin/su` для старых `stat64`-семейств; это может влиять на проверки существования/метаданных `su`, но влияние на конкретные Android пакеты не установлено. Native `execve`, `read`, `faccessat` и fd-based `fstat64` выглядят охваченными в reference-маршрутизации; это source-level вывод, а не runtime гарантия. Установка и загрузка остаются запрещёнными до отдельных AVB/recovery/runtime gates.

Следующие необходимые проверки, без изменения workflow/source и без запуска сборки:

1. Извлечь закреплённые T220 OSRC base + T225 delta и приложить exact source excerpts/hashes для `fs/stat.c`, `fs/open.c`, `fs/read_write.c`, `fs/exec.c`, `arch/arm64/include/asm/unistd32.h`, `include/linux/sched.h`, `include/linux/seccomp.h`, `kernel/cred.c`, `security/selinux/avc.c`.
2. Получить из уже сохранённого Build #346/349 контекста post-injection diff/hash `fs/stat.c` и перечислить фактически wired syscall names; отдельно проверить `stat64`, `lstat64`, `fstatat64`.
3. Сверить manager APK build 33355 и его минимальную поддерживаемую driver/UAPI логику; затем провести только разрешённый runtime handshake отдельно от compile evidence.
4. Сравнить `struct seccomp` и `task_struct` по DWARF/debug info stock-vs-KSU, если доступно; сохранить проверку Samsung macro probes именно по exact source.
5. Не начинать C100 и не устанавливать ядро до независимой проверки C99 и закрытия оставшихся audit gates.

## Итоговый вердикт

**NO-GO** для утверждения о полном 32-bit compat syscall coverage, установки или runtime совместимости на SM-T225. Причина — установленный пробел в compat path-stat hook coverage и отсутствие exact T225 patched-source/runtime доказательств.

Для ограниченного утверждения «patched KernelSU Next source/compile path на Linux 4.19.191 в manual-hook режиме» остаётся **CONDITIONAL GO**: pin и UAPI 5 согласованы с сохранённым compile evidence, Kprobes не выбраны, seccomp legacy path сохранён. Это не меняет общий HOLD/NO-GO для устройства.

## Источники

- [PR #55](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/pull/55), HEAD `935db88e87b688d9dd2762ddbb4384d036f51f30` (draft/open, not merged).
- [Workflow source pin, UAPI and hooks](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/.github/workflows/t225-beye4-kernelsu-compile-test.yml#L828-L1110).
- [Build #346/#349 Kbuild dry-run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/docs/build-reports/run-47666649017/ksu-kbuild-dry-run.txt).
- [Build #346/#349 compatibility-backport hashes](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/docs/build-reports/run-47666649017/ksu-compatibility-backports.txt).
- [Build #346/#349 UAPI compatibility record](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/docs/build-reports/run-47666649017/ksu-uapi-compatibility.txt).
- [Pinned KernelSU Next commit](https://github.com/KernelSU-Next/KernelSU-Next/commit/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a).
- [Prior tracked C98 report](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/blob/audit/c96-config-parity-reconciliation/docs/audits/C98-KERNELSU-NEXT-4.19-HOOK-AND-COMPAT-AUDIT.md).
- [Samsung 4.19 reference mirror](https://github.com/gta7lite/android_kernel_samsung_ot8/tree/4497b6897b9d97053bcd99c2551ef2356cb69278) — not the exact T225XXSBEYE4 archive.
