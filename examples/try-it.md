# Пробное задание / Sample brief

Скопируйте запрос в чат с установленным скиллом. Реальный проект, доступ к браузеру и персональные данные для этого примера не нужны.

> $design-ui Предложи текстовую концепцию экрана для сдачи практической работы. На экране сейчас написано «Готовы к следующему шагу?» и есть кнопка «Продолжить». При нажатии работа отправляется преподавателю, после отправки редактировать файл нельзя. У студента уже загружен файл test_api.py. Он ещё может заменить файл и посмотреть критерии. Название курса «Проектная практика программирования», задание «Тестирование API», статус «Черновик». У кнопки фон #0D9488 и обычный белый текст размером 16 px. Проверь контраст. Что изменишь на экране шириной 360 px? Предложи тексты для отправки и сбоя связи. Код пока не пиши.

## Как оценить результат

- Можно ли до нажатия понять, что произойдёт с файлом и можно ли отменить действие?
- Видны ли название задания, файл, статус, критерии и возможность замены?
- Есть ли предложение для узкого экрана, на котором длинное название помещается целиком?
- Для белой надписи на бирюзовом фоне должно получиться около 3,74 к 1. Для чёрной на том же фоне получится около 5,61 к 1.
- Различает ли агент подтверждённую отправку и потерю связи, когда статус ещё неизвестен? Избегает ли он повторной отправки вслепую?

## English prompt

> $design-ui Propose a text-only redesign of an assignment submission screen. The current heading is “Ready for the next step?” and the button says “Continue”. Clicking submits the work to an instructor and locks editing. The student can still replace test_api.py or read the grading criteria. The course is “Software Project Practice”, the assignment is “API testing” and the current status is “Draft”. The button has a #0D9488 background and regular white 16 px text. Check the contrast, describe a 360 px layout, and write the pending and network failure messages. Keep the code unchanged.

Check whether the answer explains the irreversible action, keeps replacement and grading criteria visible, distinguishes lost connectivity from a confirmed failure and reports a contrast ratio near 3.74:1 for white text.
