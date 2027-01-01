"""MIT · Qury Atlas contributors. Offline bilingual line ranker, no task learning.

The only training data are the examples below. A regularized linear classifier
learns token, boundary and character n-gram weights by integer coordinate descent.
A low margin or a contradictory restatement leaves the answer blank. The score
is a ranking signal for a human, not a probability or permission to act.
"""
from concurrent.futures import CancelledError
from hashlib import sha256
from threading import Event
from types import MappingProxyType
import json
import re

MODEL = "atlas-action-v1"
_FIELDS = ("facts", "summary", "next")
_SEED, _ROUNDS, _RIDGE, _UNIT, _MIN = 317, 7, 96, 32768, 62

# Independent synthetic lines, one observation between separators. No field labels.
_ACTIONS = """
Проверить контрольные суммы | Сверить список книг | Сравнить два образца
Передать чертёж инженеру | Согласовать дату с командой | Обновить расписание
Заменить лампу в коридоре | Снять показания счётчика | Назначить встречу
Запросить доступ к стенду | Добавить примеры к инструкции | Открыть черновик
Подготовить ответы для встречи | Составить перечень ошибок | Скачать новый прайс
Исправить опечатку | Забронировать аудиторию | Внести поправки в схему
Подтвердить адрес доставки | Проверить крепления | Провести пробную печать
Записать показания | Отправить фото заказчику | Распечатать билет
Собрать статистику | Выбрать материал для обложки | Уточнить остаток на складе
Связаться со службой поддержки | Утром проверить резерв | Принести журнал
Подпишите акт | Сравните размеры | Подготовьте письмо | Сверьте суммы
Проверьте макет до обеда | Уточните список | Сохраните образец
Покажите маршрут группе | Отправьте заявку | Запишите показания
Следующий шаг: запросить образец | Дальше оформить заявку | Требуется уточнить дату
План на завтра: обсудить бюджет | Сегодня нужно утвердить схему | Надо измерить стол
Необходимо сверить расписание | Нужно позвонить дизайнеру | Осталось подписать акт
Теперь нужно собрать материалы | Затем обновить адрес | Предстоит согласовать текст
Нужно заказать новую карту | Задача: измерить длину провода | Осталось передать ключ
После проверки обновить справку | До пятницы отправить заявку | Дальше: проверить расчёт
Review the floor plan | Review notes from both groups | Check the new draft
Confirm arrival with the driver | Confirm the start date | Prepare a blank form
Collect samples from each box | Send the timetable to the desk | Send a follow-up
Compare estimates for both desks | Check ink levels | Update installation notes
Update the route map | Call the editor | Save the original drawing | Open a ticket
Request access for the builder | Inspect the stage | Verify delivery with the courier
Print a second copy | Measure the wall | Write the release note | Create an index
Contact suppliers on Monday | Record humidity in the room | Order more lights
Schedule a second visit | Label the samples | Draft an email | Share the signed plan
Fix the first heading | Test the cables | Rename the cards | Add a proof of delivery
Publish the updated handbook | Sign the approval sheet | Arrange a safety check
Find a spare key | Match the labels to the boxes | Replace worn labels
Copy the new files | Submit the report | Ask for a new drawing | Decide on a date
Export the approved list | Book two tables | Upload the photos | Prepare an outline
Please send a summary | Please update the schedule | Please confirm the count
Next step: review the sketches | Next: ask for estimates | Next step is to print the list
We need to collect the tickets | Still need to revise the list | To do: order a lamp
Action: confirm dimensions | Need to check the draft | Tomorrow, check the route
Remaining task: note the voltage | Follow up with the workshop | Next, compare both samples
"""

_INACTIVE = """
Черновик уже готов | Перечень составлен | Работу закончили | Тираж доставлен
Данные проверены | Подрядчик подтвердил дату | Проект завершён | Сборка прошла
Письмо отправлено | Дизайн утвердили вчера | Договор подписан | Встреча состоялась
Мы уже проверили макет | Все правки внесены | Проверка пройдена | План обновлён
Подписи собраны | Сверка закончена | Файлы переданы | Заказ закрыт
Срок истёк | Цена согласована | Осталось два экземпляра | Доступ получен
Дальше ничего не нужно | Действий нет | Всё сделано | На столе три журнала
Это справочная запись | Срок: май | В комнате пять человек | Температура стабильна
Первый этаж | Вечером смена | В журнале много записей | Риски неизвестны
Можно ли показать чертёж? | Когда привезут заказ? | Нужно ли открыть склад?
Надо ли повторить? | Где акт? | Как проверить доступ? | Какой материал выбрать?
Согласование отменено | Выставку отменили | Решение утратило силу
Отменено: отправить письмо | Отмена: заказать бумагу | Отменён старый план
Не отправлять письмо | Не менять расписание | Не нужно обновлять документы
Заменить панель — отменено | Уточнить адрес — сделано | Запросить доступ — выполнено
Проверить размер: уже готово | Назначить встречу (отменено) | Подготовить письмо — отложено
Позвонить в мастерскую — не требуется | Отправить список больше не нужно
Ждём ответа отдела | Нужен ключ | Блокер: нет согласования | Работы заблокированы
Нельзя начинать до ответа | Печать приостановлена | Доступа нет | Ожидаем подпись
Не можем получить доступ | Мешает задержка поставки | Команда ждёт решения
Нет данных для расчёта | Невозможно продолжить | Для отправки не хватает подписи
Задача отложена до мая | Проверить данные нельзя | Пока нельзя установить обновление
Следующий шаг не определён | Заявка ещё на рассмотрении | Нет свободного времени
The file was signed | All copies have been printed | The room is ready | Done
We already updated the map | Checked the lock yesterday | Report delivered on time
Work finished | The list is final | They compared the two drafts | Everything is complete
All items arrived | The form has been submitted | New timetable received
Already sent to the workshop | The order is closed | The design was approved
Approved by the owner | Delivery confirmed | Review completed | Tests passed
The room seats five | There are two exits | Total: thirty units | Sample notes
The estimate includes tax | Budget is fixed | Three items left | The room is green
Work is in progress | The goal is one page | The draft is on the desk
When can we start? | Which version is final? | Should we order a copy?
Can you read the plan? | How many samples? | Is it ready? | How to print the chart?
No further action | No action required | Nothing left to do | No decision yet
Cancelled | The old plan was withdrawn | Task canceled | Skip this step
Cancelled: order the display | Canceled: call the supplier | Cancelled: prepare an invoice
Do not publish the draft | Do not order supplies | No need to call the driver
Send the note - cancelled | Check the map (already done) | Print the list: canceled
Review the signs — completed | Request a sample — withdrawn | Order paper — on hold
Update the card: blocked | Publish the design — deferred | Do not send anything
Waiting on feedback | Waiting for a key | On hold pending review | Blocked by missing files
Cannot proceed without permission | The work is paused | Still awaiting delivery
Access denied | No access to the studio | Client has not replied | Blocker: funding
Printing is blocked | We cannot continue | Need approval first | Not ready to start
Pending a response | The decision was postponed | Unable to continue at present
"""


def _examples():
    for target, group in ((_UNIT, _ACTIONS), (-_UNIT, _INACTIVE)):
        for row in group.splitlines():
            for part in row.split("|"):
                if part.strip():
                    yield target, part.strip()


def _features(line):
    tokens = re.findall(r"[^\W\d_]+|[^\w\s]", line.casefold())
    terms = [t for t in tokens if t.isalpha()]
    if not terms:
        return {}, ""
    x = {"bias": 4, "lead:" + terms[0]: 10, "pair:" + " ".join(terms[:2]): 5}
    for term in tokens:
        x["word:" + term] = 6
        for n in range(2, min(4, len(term)) + 1):
            x["end:" + term[-n:]] = 3
    for n in range(2, min(5, len(terms[0])) + 1):
        x["suffix:" + terms[0][-n:]] = 5
        x["prefix:" + terms[0][:n]] = 3
    text = " " + " ".join(terms) + " "
    for n in (3, 4):
        for i in range(len(text)-n+1):
            x["gram:" + text[i:i+n]] = 1
    # Keep quantities distinct in the overlap check even though the ranker
    # does not use particular quantities as evidence of an action.
    span = " " + " ".join(re.findall(r"[^\W_]+", line.casefold())) + " "
    return x, span


def _dot(weights, vector):
    return sum(weights.get(k, 0) * v for k, v in vector.items())


def _train():
    # Fixed integer updates keep the same weights across platforms and hash seeds.
    samples = []
    for target, line in _examples():
        x, _ = _features(line)
        samples.append([target, x, _RIDGE + sum(v*v for v in x.values()), 0])
    weights, seed = {}, _SEED
    for _ in range(_ROUNDS):
        for i in range(len(samples)-1, 0, -1):
            seed = (1664525 * seed + 1013904223) % (2**32)
            j = seed % (i+1)
            samples[i], samples[j] = samples[j], samples[i]
        for row in samples:
            target, x, norm, alpha = row
            residual = target - _dot(weights, x) - _RIDGE * alpha
            step = (residual + norm//2) // norm
            row[3] += step
            for k, v in x.items():
                weights[k] = weights.get(k, 0) + step*v
    return weights


_WEIGHTS = _train()
_ID = sha256(json.dumps([MODEL, _SEED, _ROUNDS, _RIDGE, _UNIT, _MIN, list(_examples()), _WEIGHTS],
                        sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest()
_WEIGHTS = MappingProxyType(_WEIGHTS)


def fingerprint() -> str:
    return _ID


def validate(fields: dict) -> None:
    """Enforce a shared 8 KiB payload, 96 lines total, 512 characters per line."""
    if type(fields) is not dict or set(fields) != set(_FIELDS):
        raise ValueError("Expected facts, summary and next")
    total = count = 0
    for key in _FIELDS:
        text = fields[key]
        if type(text) is not str or len(text) > 8192 or re.search(
                r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", text):
            raise ValueError("Invalid input")
        lines = text.splitlines()
        total += len(text.encode("utf8"))
        count += len(lines)
        if total > 8192 or count > 96 or any(len(line) > 512 for line in lines):
            raise ValueError("Text exceeds model limits")


def infer(fields: dict, cancel: Event) -> dict:
    if cancel.is_set():
        raise CancelledError()
    validate(fields)
    ranked = []
    for key in _FIELDS:
        for line in fields[key].splitlines():
            if cancel.is_set():
                raise CancelledError()
            x, text = _features(line)
            if text:
                ranked.append((_dot(_WEIGHTS, x), text, key, line))
    # Do not promote an action repeated inside a negative statement. This is
    # token-span containment, not a field preference or a list of trigger words.
    eligible = [item for item in ranked
                if not any(peer is not item and peer[0] < 0 and item[1] in peer[1] for peer in ranked)]
    if cancel.is_set():
        raise CancelledError()
    margin, _, key, quote = max(eligible, key=lambda item: item[0], default=(-_UNIT, "", "", ""))
    score = min(100, max(0, 50 + 50 * margin // _UNIT))
    tied = any(peer[0] == margin and peer[3] != quote for peer in eligible)
    if score < _MIN or tied:
        return dict(quote="", field="", score=score, label="abstain")
    return dict(quote=quote, field=key, score=score, label="action")
