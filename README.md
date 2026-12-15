# Транслятор конфигурационного языка в YAML

Домашняя работа по конфигурационному управлению.
Вариант №15.

Инструмент командной строки для преобразования
учебного конфигурационного языка в формат YAML.

## Примеры использования

### 1. Конфигурация сервера

Входной текст:

```text
=begin
Конфигурация сервера
=cut

var BaseRAM 16
var SystemPorts { 22. 80. }
var SecurePorts { 443. }

([
    Server : ([
        CPU : 8,
        RAM : ^(+ BaseRAM 16),
        Storage : 512
    ]),
    Ports : ^(concat SystemPorts SecurePorts)
])
```

Результат:

```yaml
Server:
  CPU: 8
  RAM: 32
  Storage: 512
Ports:
- 22
- 80
- 443
```

### 2. Конфигурация учебного процесса

Входной текст:

```text
var TotalHours 72
var LectureHours 24

([
    Course : ([
        TotalHours : ^(+ TotalHours 0),
        Lectures : ^(+ LectureHours 0),
        Practice : ^(- TotalHours LectureHours)
    ]),
    Groups : { 101. 102. 103. },
    MaxScore : 100
])
```

Результат:

```yaml
Course:
  TotalHours: 72
  Lectures: 24
  Practice: 48
Groups:
- 101
- 102
- 103
MaxScore: 100
```

### 3. Конфигурация теплицы

Входной текст:

```text
var BaseTemperature 20

([
    Climate : ([
        DayTemperature : ^(+ BaseTemperature 5),
        NightTemperature : ^(- BaseTemperature 3),
        Humidity : 70
    ]),
    Irrigation : ([
        Duration : 15,
        Schedule : { 6. 12. 18. }
    ]),
    Sensors : {
        ([ Id : 1, Zone : 1 ]).
        ([ Id : 2, Zone : 2 ]).
    }
])
```

Результат:

```yaml
Climate:
  DayTemperature: 25
  NightTemperature: 17
  Humidity: 70
Irrigation:
  Duration: 15
  Schedule:
  - 6
  - 12
  - 18
Sensors:
- Id: 1
  Zone: 1
- Id: 2
  Zone: 2
```