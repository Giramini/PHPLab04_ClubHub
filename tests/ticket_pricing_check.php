<?php
declare(strict_types=1);
// Chạy: php tests/ticket_pricing_check.php — kiểm tra 3 class cài đặt TicketPricing (T01–T04).
require __DIR__ . '/bootstrap.php';

$hackathon = makeEvent(30, 60, 100000);   // giống sự kiện #1: còn 30 ngày, 60 chỗ, 100.000 đ
$music     = makeEvent(3, 150, 30000);    // giống #3: còn 3 ngày
$blood     = makeEvent(14, 200, 0);       // giống #4: miễn phí
$football  = makeEvent(10, 40, 50000);    // giống #2
$workshop  = makeEvent(5, 2, 20000);      // giống #5: sức chứa 2

echo "== Danh sách loại vé đăng ký trong Tickets::all() ==" . PHP_EOL;
foreach (Tickets::all() as $code => $t) {
    echo "  $code → " . $t::class . ' (' . $t->label() . ')' . PHP_EOL;
}
check('Mọi loại vé đều implements TicketPricing',
      array_filter(Tickets::all(), fn($t) => !$t instanceof TicketPricing) === []);

echo PHP_EOL . "== T01 StandardPricing ==" . PHP_EOL;
$std = Tickets::find('standard');
check('Luôn áp dụng (kể cả sự kiện miễn phí)', $std->isAvailable($blood) && $std->isAvailable($music));
check('Giá = giá gốc 100.000', $std->price($hackathon) === 100000);

echo PHP_EOL . "== T02 EarlyBirdPricing ==" . PHP_EOL;
$early = Tickets::find('early');
check('Còn 30 ngày → áp dụng', $early->isAvailable($hackathon));
check('Giá 100.000 → 80.000', $early->price($hackathon) === 80000);
check('Còn 3 ngày → KHÔNG áp dụng', !$early->isAvailable($music));
check('Sự kiện miễn phí → KHÔNG áp dụng', !$early->isAvailable($blood));
check('Còn đúng 7 ngày + 1 phút → áp dụng', $early->isAvailable(makeEvent(7 + 1 / 1440)));
check('Còn 6 ngày 23 giờ → KHÔNG áp dụng', !$early->isAvailable(makeEvent(7 - 1 / 24)));

echo PHP_EOL . "== T03 GroupPricing ==" . PHP_EOL;
$group = Tickets::find('group');
check('Sức chứa 60, có phí → áp dụng, 90.000', $group->isAvailable($hackathon) && $group->price($hackathon) === 90000);
check('Bóng đá 50.000 → 45.000', $group->price($football) === 45000);
check('Sức chứa 2 → KHÔNG áp dụng', !$group->isAvailable($workshop));
check('Miễn phí → KHÔNG áp dụng', !$group->isAvailable($blood));

echo PHP_EOL . "== T04 Đa hình: Tickets::availableFor() ==" . PHP_EOL;
$show = function (string $name, Event $e): array {
    $codes = array_keys(Tickets::availableFor($e));
    $parts = array_map(fn(TicketPricing $t) => $t->label() . ' = ' . money($t->price($e)), Tickets::availableFor($e));
    echo "  $name: " . implode(' | ', $parts) . PHP_EOL;
    return $codes;
};
require BASE_PATH . '/app/core/helpers.php';
check('Hackathon (30 ngày): standard, early, group', $show('Hackathon', $hackathon) === ['standard', 'early', 'group']);
check('Đêm nhạc (3 ngày): standard, group', $show('Đêm nhạc', $music) === ['standard', 'group']);
check('Hiến máu (miễn phí): chỉ standard 0 đ', $show('Hiến máu', $blood) === ['standard']);
check('Tickets::find("vip") = null (whitelist)', Tickets::find('vip') === null);

summary();
