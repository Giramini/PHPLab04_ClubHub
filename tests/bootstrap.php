<?php
declare(strict_types=1);
// Nạp class cho các file kiểm thử chạy bằng terminal (không cần web server, không cần DB).
define('BASE_PATH', dirname(__DIR__));
date_default_timezone_set('Asia/Ho_Chi_Minh');
spl_autoload_register(function (string $class): void {
    foreach (['core', 'models', 'services', 'services/tickets'] as $dir) {
        $file = BASE_PATH . "/app/$dir/$class.php";
        if (is_file($file)) {
            require $file;
            return;
        }
    }
});

$GLOBALS['passed'] = $GLOBALS['failed'] = 0;

function check(string $name, bool $ok): void
{
    $ok ? $GLOBALS['passed']++ : $GLOBALS['failed']++;
    echo ($ok ? '[PASS] ' : '[FAIL] ') . $name . PHP_EOL;
}

/** Chạy $fn và trả về true nếu nó ném đúng loại exception. */
function throws(callable $fn, string $class = InvalidArgumentException::class): bool
{
    try {
        $fn();
    } catch (Throwable $ex) {
        return $ex instanceof $class;
    }
    return false;
}

function summary(): void
{
    echo PHP_EOL . "Tổng: {$GLOBALS['passed']} PASS, {$GLOBALS['failed']} FAIL" . PHP_EOL;
    exit($GLOBALS['failed'] > 0 ? 1 : 0);
}

/** Sự kiện mẫu bắt đầu sau $days ngày. */
function makeEvent(float $days, int $capacity = 60, int $price = 100000, int $registered = 0): Event
{
    $start = (new DateTimeImmutable())->modify(sprintf('%+d minutes', (int)round($days * 24 * 60)));
    return new Event('Hackathon 24h', 'Mô tả đủ dài cho sự kiện.', 'academic', 'Hội trường A',
                     $start, $capacity, $price, 1, null, $registered);
}
