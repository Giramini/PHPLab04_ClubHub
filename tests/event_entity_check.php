<?php
declare(strict_types=1);
// Chạy: php tests/event_entity_check.php — kiểm tra encapsulation của entity Event (E03, E05).
require __DIR__ . '/bootstrap.php';

echo "== Entity Event ==" . PHP_EOL;
$e = makeEvent(30);
check('Tạo sự kiện hợp lệ', $e->title() === 'Hackathon 24h' && $e->price() === 100000);
check('setPrice(-5) ném InvalidArgumentException', throws(fn() => $e->setPrice(-5)));
check('Giá không đổi sau khi gán sai', $e->price() === 100000);
check('setPrice(1_000_001) bị chặn', throws(fn() => $e->setPrice(1_000_001)));
check('setCapacity(0) bị chặn', throws(fn() => $e->setCapacity(0)));
check('setCapacity(1001) bị chặn', throws(fn() => $e->setCapacity(1001)));
check('setCategory("x\' OR 1=1") bị chặn', throws(fn() => $e->setCategory("x' OR 1=1")));
check('setTitle("ab") (ngắn hơn 3) bị chặn', throws(fn() => $e->setTitle('ab')));
check('Không gán thẳng được $e->capacity (private)', throws(fn() => $e->capacity = 0, Error::class));

$full = makeEvent(5, 2, 20000, 2);
check('Sức chứa 2, đã có 2 người → isFull()', $full->isFull() && $full->seatsLeft() === 0);
check('Giảm capacity xuống dưới số đã đăng ký bị chặn', throws(fn() => $full->setCapacity(1)));
check('makeEvent(-2)->hasStarted() = true', makeEvent(-2)->hasStarted());
check('makeEvent(3)->hasStarted() = false', !makeEvent(3)->hasStarted());
check('categoryLabel() = "Học thuật"', $e->categoryLabel() === 'Học thuật');

echo PHP_EOL . "== Event::fromInput (dữ liệu form) ==" . PHP_EOL;
[$ev, $errors] = Event::fromInput([
    'title' => 'A', 'description' => 'ngắn', 'category' => 'x', 'location' => '',
    'start_at' => '2020-01-01T08:00', 'capacity' => '0', 'price' => '-5',
]);
check('Dữ liệu sai → không tạo object', $ev === null);
check('Đủ 7 lỗi theo từng trường', count($errors) === 7);
check('Lỗi ngày ở quá khứ', ($errors['start_at'] ?? '') === 'Thời gian bắt đầu phải ở tương lai.');
check('Lỗi sức chứa 0', ($errors['capacity'] ?? '') === 'Sức chứa từ 1 đến 1.000 người.');
check('Lỗi giá -5', ($errors['price'] ?? '') === 'Giá vé từ 0 đến 1.000.000 đ.');

[, $errors] = Event::fromInput(['start_at' => '31/12/2030'] + ['title' => 'Hackathon']);
check('Sai định dạng datetime-local → "Ngày giờ không hợp lệ."', ($errors['start_at'] ?? '') === 'Ngày giờ không hợp lệ.');

$future = (new DateTimeImmutable('+10 days'))->format('Y-m-d\TH:i');
$ok = ['title' => 'Giải bóng đá', 'description' => 'Giải giao hữu giữa các lớp.', 'category' => 'sport',
       'location' => 'Sân KTX', 'start_at' => $future, 'capacity' => '40', 'price' => '50000'];
[$ev, $errors] = Event::fromInput($ok);
check('Dữ liệu đúng → Event, không lỗi', $ev instanceof Event && $errors === []);
[, $errors] = Event::fromInput(['capacity' => '1'] + $ok, 5, null, 2);
check('Sửa: capacity 1 < 2 người đã đăng ký → lỗi E05',
      ($errors['capacity'] ?? '') === 'Sức chứa không được nhỏ hơn số người đã đăng ký (2).');

summary();
