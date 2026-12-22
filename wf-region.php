<?php
// Server GeoIP only. Never use a client-supplied country header or IP parameter.
header('Cache-Control: private, no-store, max-age=0');
header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
header('X-LiteSpeed-Cache-Control: no-cache');
$country = $_SERVER['GEOIP_COUNTRY_CODE'] ?? $_SERVER['GEOIP2_COUNTRY_CODE'] ?? '';
$enabled = $country === 'PK' && ($_SERVER['HTTP_SEC_GPC'] ?? '') !== '1';
echo json_encode(['limited' => $enabled]);
