# Документация ArchVerity Demo

**Актуальная версия: 7.4.0.** Начните с [главной страницы](../README.md): короткая запись, первая проверка и таблица «контракт → изменение → вердикт». Что именно выполнено на 7.4.0, записано в [протоколе прогона](evidence/release-7.4.0-20261223/README.md) с ответами инструментов.

**Проверить плагин целиком:** [contract-lab](../projects/contract-lab/README.md). Пять сервисов, 50 изменений с известным ответом, ветка на каждое изменение и команда, которая сверяет ответы запущенной IDE. Порядок действий на русском: [проверка на 50 изменениях](DEMO_RUNBOOK_RU.md#проверка-плагина-на-50-изменениях).

| Контракт | Лаборатория | Вердикт 7.4.0 |
| --- | --- | --- |
| HTTP-метод, OpenFeign | [first-result](../projects/first-result/README.md) | Breaking, `AFG-HTTP-001` |
| HTTP между двумя Git-репозиториями | [spring-pr-evidence](../projects/spring-pr-evidence/README.md) | Not safe to merge: 1 break |
| Порядок выкладки, `DROP COLUMN` при живой старой версии | [hard-cases](../projects/hard-cases/README.md) | No deploy order is safe; Breaking |
| Kafka payload, Boot 4 | [kafka-boot-lab](../projects/kafka-boot-lab/README.md) | Breaking; совместимый вариант проходит |
| Переход Spring Boot 3 → 4, Jackson 3 | [boot-upgrade](../projects/boot-upgrade/README.md) | 4 wire changes, 4 proven to break |

[Запуск всех лабораторий](DEMO_RUNBOOK_RU.md) описывает подготовку среды и запись результатов. [План проверок](DEMO_PLAN.md) и [сверка зарегистрированных точек входа](DEMO_COVERAGE.md) нужны тому, кто поддерживает набор.

## Руководства прежних версий

Старые названия вкладок и их нынешние места собраны в [HISTORY](HISTORY.md#renamed-tabs). [ArchVerity в картинках](VISUAL_GUIDE_RU.md) снят на 6.1.0–6.1.3, [маршрут](PRODUCT_TOUR_RU.md) и [English tour](PRODUCT_TOUR_EN.md) на 5.8.2.

| Задача | Руководство |
| --- | --- |
| Воспроизвести сложные ошибки смешанных версий, старого JPA reader и Kafka history | [Три native-кейса ArchVerity 6.1.0: исходники, снимки и контроль исправления](../projects/hard-cases/README.md) |
| Провести демонстрацию с нуля | [Запуск всех лабораторий](DEMO_RUNBOOK_RU.md) |
| Проследить Kafka profiles, UNKNOWN → доказанное расхождение → исправление и разные cluster scopes | [Kafka: статья, видео и шесть native exports](KAFKA_PROFILES_ARTICLE_RU.md) |
| Разобрать компилируемый POST/PUT пример и проверить исправление в 3.0.4 | [Практическая статья для Java/Spring-разработчиков](FIRST_RESULT_ARTICLE_RU.md) |
| Найти функцию в версии 6.1.3 и увидеть экран | [Каталог функций и команд](FEATURE_CATALOG_RU.md) · [Руководство со снимками](VISUAL_GUIDE_RU.md) |
| Повторить один из старых сценариев | [62 исторические группы функций, рецепты для 5.8.2](ALL_FUNCTIONS_RU.md) |
| Проверить конкретную кнопку, команду, настройку или editor extension | [Все зарегистрированные точки входа](ENTRY_POINTS_RU.md) |
| Найти fixture и прежний capability ID | [Каталог функций и входов](FEATURE_CATALOG.md) |
| Проверить архитектуру, baseline и Changes | [Архитектурный walkthrough и 19 мутаций](ARCHITECTURE_WALKTHROUGH_RU.md) |
| Проверить submodule-only rules и семь keystore-форматов | [Иконки и crypto inputs](ICON_AND_KEYSTORE_INPUTS_RU.md) |
| Подготовить Tools/MCP/SSH/licensing/Split Mode | [Средовые инструкции](ENVIRONMENT_CHECKS_RU.md) |
| Проверить Kafka profiles, cluster scope и UNKNOWN | [12 Kafka-сценариев](../projects/kafka-profile-lab/README.md) |
| Записать actual positive/negative/recovery result | [Шаблон прогона](RUN_RECORD.md) |
| Посмотреть реально выполненные проверки | [Verification record](VERIFICATION_RU.md) |
| Текущие результаты и сохранённая история retry-listener auto-fix | [Результаты для 5.8.2 и история](CURRENT_VERIFICATION_RU.md) |
| Связать каждую функцию с тестами, исправлениями и оставшимися проверками | [Функциональная проверка](FUNCTIONAL_AUDIT_RU.md) |
| Понять происхождение исходников и зависимостей | [NOTICE](../NOTICE.md) |

## Документы проектов

- [contract-lab](../projects/contract-lab/README.md): вся система целиком, 50 изменений с известным ответом.
- [first-result](../projects/first-result/README.md): первый HTTP mismatch и исправление.
- [workspace](../projects/workspace/README.md): основная архитектура, Impact и developer tools.
- [api-lab](../projects/api-lab/README.md): реальные HTTP/WebSocket/gRPC и scenario DSL.
- [mobile-lab](../projects/mobile-lab/README.md): RN/Expo, scripts, bundle и device prerequisites.
- [runtime-evidence](../projects/runtime-evidence/README.md): реальные Actuator/verification inputs и identity-bound capture.
- [kafka-boot-lab](../projects/kafka-boot-lab/README.md): обычный Boot 3.5/4, required/additive, customization и historical-reader.
- [kafka-profile-lab](../projects/kafka-profile-lab/README.md): profiles, external overrides, отдельные scopes и actual JSON oracle.

Полное руководство сохраняет 62 исторические группы из inventory 3.0.3;
рецепты и зарегистрированные controls сопоставляются с исходниками **5.8.2**.
Точные числа выводятся source-bound checker и сгенерированным каталогом;
исторические количества сохраняют свои датированные записи.
`suite-support/check_suite.py` проверяет
входы и подготовленные рецепты; maintainer с исходниками добавляет
`--plugin-source <source-root> --require-source`.
Порядок source comparison также описан в
[HISTORY](HISTORY.md#maintainer-checks).
Actual IDEA/device/MCP/remote outcomes записываются по выбранной версии и проекту.

Для воспроизведения маршрута 5.8.2 выбирайте эту версию и поддерживаемую ею IDEA. Для знакомства с интерфейсом 6.1 используйте [руководство со снимками](VISUAL_GUIDE_RU.md).
[Историческая запись 3.0.4](VERIFICATION_RU.md#выпуск-304--05102026)
относится к старым Kafka-видео и exports; это не текущая инструкция установки.

## Лаборатория Spring Boot upgrade

[boot-upgrade](../projects/boot-upgrade/README.md) — отдельный HTTP/JSON-проект: настоящие Boot 3/4 мапперы, четыре риска, явное исправление и mapper-unknown control. Подготовка: `python -B -X utf8 suite-support/prepare_project.py --project boot-upgrade --output ../archverity-upgrade-demo`.

## Обычный Spring Boot Kafka

[kafka-boot-lab](../projects/kafka-boot-lab/README.md) использует Boot 3.5.7/4.0.0
и их реальные Spring Kafka/Jackson библиотеки. Подготовьте новый Git-root через
`suite-support/prepare_boot_kafka_case.py`: `--boot-line 35|40`,
`--case baseline|remove-required|add-optional|customizer-control|historical-reader`.
Compile не запускает брокер. Анализ, контроль отсутствующего evidence и история
producer из Git base проверяются отдельно от runtime delivery.
