<?php
declare(strict_types=1);

if (!defined('LS_INVITE_CONTEXT')) {http_response_code(404);exit;}

function ls_invite_google_photo(mixed $value): ?string {
    if (!is_string($value) || strlen($value) > 700) return null;
    // Only a Google profile-image host, no credentials, port, query, or redirect target.
    return preg_match('~^https://lh[1-9][0-9]?\.googleusercontent\.com/[A-Za-z0-9_/=.-]+$~D', $value)
        && !str_contains($value, '..') ? $value : null;
}

function ls_invite_verified_google_picture(string $credential, array $user): ?string {
    // Called only after ls_gis_finish validated this exact Google credential.
    // No claims read here are used to authenticate or identify an account.
    $parts=explode('.', $credential);
    if (count($parts)!==3 || strlen($parts[1])>16384) return null;
    $payload=base64_decode(strtr($parts[1], '-_', '+/'), true);
    if ($payload===false) return null;
    $data=json_decode($payload,true,12);
    if (!is_array($data) || !is_string($data['sub']??null) || $data['sub']!==($user['sub']??null)) return null;
    return ls_invite_google_photo($data['picture']??null);
}

function ls_invite_name(mixed $value): string {
    return is_string($value) && !str_contains($value,'@') ? trim($value) : '';
}

function ls_invite_portal_photo(array $profile): ?array {
    $encoded=$profile['photo']['data']??null;
    if (!is_string($encoded) || strlen($encoded)>700000) return null;
    $buf=base64_decode($encoded,true);
    if ($buf===false) return null;
    try {
        $image=ls_profile_image($buf);
        return ['bytes'=>$buf,'mime'=>$image['mime']];
    } catch (Throwable $e) {return null;}
}

function ls_invite_send(?array $user, string $mode, string $base): never {
    header('Cache-Control: private, no-store, max-age=0');
    header('Cross-Origin-Resource-Policy: same-origin');
    header('X-Content-Type-Options: nosniff');
    if (($_SERVER['REQUEST_METHOD']??'')!=='GET' || ($_SERVER['HTTP_X_LIVRESOM_INVITE']??'')!=='1'
        || !in_array($_SERVER['HTTP_SEC_FETCH_SITE']??'', ['', 'same-origin'], true)) {
        ls_json(['available'=>false],403);
    }
    if ($mode==='presence') ls_json(['available'=>$user!==null]);
    if (!$user) ls_json(['available'=>false],401);
    if (!in_array($mode,['identity','photo'],true)) {http_response_code(404);exit;}
    $profile=[];
    try {
        if (is_string($user['sub']??null)) $profile=ls_profile_read($base,$user['sub']);
    } catch (Throwable $e) { /* Use the authenticated Google profile if the Portal profile is unavailable. */ }
    $name=ls_invite_name($profile['name']??null);
    if ($name==='') $name=ls_invite_name($user['name']??null);
    if ($name==='') ls_json(['available'=>false],404);
    $portalPhoto=ls_invite_portal_photo($profile);
    $googlePhoto=ls_invite_google_photo($user['picture']??$user['google_picture']??null)
        ?? ls_invite_google_photo($_SESSION['ls_invite_picture']??null);
    $canReadGoogle=$googlePhoto!==null && function_exists('curl_init');
    if ($mode==='identity') ls_json(['name'=>$name,'photo'=>$portalPhoto!==null || $canReadGoogle]);
    if ($portalPhoto!==null) {
        header('Content-Type: '.$portalPhoto['mime']);
        header('Content-Length: '.strlen($portalPhoto['bytes']));
        echo $portalPhoto['bytes'];
        exit;
    }
    if (!$canReadGoogle) {http_response_code(404);exit;}
    // The URL comes only from a verified session. No caller-supplied URLs, redirects,
    // cookies or referrer, and bounded transfer size/time.
    if (session_status()===PHP_SESSION_ACTIVE) session_write_close();
    $buf='';
    $curl=curl_init($googlePhoto);
    if (!$curl) {http_response_code(404);exit;}
    curl_setopt_array($curl,[
        CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS,
        CURLOPT_FOLLOWLOCATION=>false,
        CURLOPT_CONNECTTIMEOUT_MS=>1200,
        CURLOPT_TIMEOUT_MS=>2100,
        CURLOPT_WRITEFUNCTION=>static function($handle,string $bytes) use (&$buf): int {
            if (strlen($buf)+strlen($bytes)>600000) return 0;
            $buf.=$bytes;
            return strlen($bytes);
        }
    ]);
    $ok=curl_exec($curl);
    $status=curl_getinfo($curl,CURLINFO_RESPONSE_CODE);
    curl_close($curl);
    $size=($ok && $status===200)? @getimagesizefromstring($buf):false;
    if (!$size || $size[0]>2048 || $size[1]>2048 || !in_array($size['mime'],['image/jpeg','image/png','image/webp'],true)) {
        http_response_code(404);exit;
    }
    header('Content-Type: '.$size['mime']);
    header('Content-Length: '.strlen($buf));
    echo $buf;
    exit;
}
