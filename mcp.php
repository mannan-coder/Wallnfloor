<?php
// Stateless Streamable HTTP endpoint. Only public, pre-generated content is accessible.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
function reply($body, $status = 200) {
    http_response_code($status);
    if ($body !== null) echo json_encode($body, JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
function failure($code, $message, $status = 200) {
    global $id;
    reply(['jsonrpc'=>'2.0','id'=>$id,'error'=>['code'=>$code,'message'=>$message]],$status);
}
function result($data) {
    global $id;
    reply(['jsonrpc'=>'2.0','id'=>$id,'result'=>$data]);
}
function outputText($text, $error=false) {
    result(['content'=>[['type'=>'text','text'=>$text]],'isError'=>$error]);
}
function tool($name,$desc,$key,$definition) {
    return ['name'=>$name,'description'=>$desc,'inputSchema'=>['type'=>'object',
        'properties'=>[$key=>$definition],'required'=>[$key],'additionalProperties'=>false],
        'annotations'=>['readOnlyHint'=>true,'destructiveHint'=>false,'openWorldHint'=>false]];
}
$id=null;
if (isset($_SERVER['HTTP_ORIGIN']) && !in_array($_SERVER['HTTP_ORIGIN'],['https://www.wallnfloor.com','https://wallnfloor.com'],true)) {
    failure(-32600,'Invalid origin',403);
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Allow: POST'); reply(null,405); }
if (strtolower(trim(explode(';',$_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') failure(-32600,'Expected application/json',415);
$versions=['2025-11-25','2025-06-18','2025-03-26'];
if (isset($_SERVER['HTTP_MCP_PROTOCOL_VERSION']) && !in_array($_SERVER['HTTP_MCP_PROTOCOL_VERSION'],$versions,true)) failure(-32600,'Unsupported version',400);
$raw=file_get_contents('php://input',false,null,0,16385);
if (strlen($raw)>16384) failure(-32600,'Request too large',413);
$msg=json_decode($raw,false,20);
if (json_last_error() !== JSON_ERROR_NONE) failure(-32700,'Parse error',400);
if (!is_object($msg) || ($msg->jsonrpc ?? '')!=='2.0' || !is_string($msg->method ?? null)) failure(-32600,'Invalid request',400);
if (!property_exists($msg,'id')) reply(null,202);
if (!is_string($msg->id) && !is_int($msg->id)) failure(-32600,'Invalid id',400);
$id=$msg->id;
$params=$msg->params ?? new stdClass();
if (!is_object($params)) failure(-32602,'Expected named parameters');
switch ($msg->method) {
case 'initialize':
    $v=$params->protocolVersion ?? '';
    result(['protocolVersion'=>in_array($v,$versions,true)?$v:$versions[0],
        'capabilities'=>['tools'=>['listChanged'=>false]],'serverInfo'=>['name'=>'wallnfloor-catalogue','version'=>'1.0.0']]);
case 'ping': result(new stdClass());
case 'tools/list':
    result(['tools'=>[
        tool('search_wallnfloor','Search public pages by English keywords. Returns up to eight matches with slugs.','query',['type'=>'string','minLength'=>1,'maxLength'=>100]),
        tool('read_wallnfloor','Read one public guide by slug returned from search. Use index for the homepage.','slug',['type'=>'string','pattern'=>'^[a-z0-9-]{1,160}$'])
    ]]);
case 'tools/call':
    $args=$params->arguments ?? null;
    if (!is_object($args) || count((array)$args)!==1) failure(-32602,'Expected one argument');
    $pages=json_decode((string)@file_get_contents(__DIR__.'/assets/wf-pages.json'),true);
    if (!is_array($pages)) outputText('Catalogue unavailable',true);
    if (($params->name ?? '')==='search_wallnfloor') {
        $q=$args->query ?? null;
        if (!is_string($q) || trim($q)==='' || strlen($q)>100) failure(-32602,'Invalid query');
        $words=preg_split('/\s+/',trim($q));
        $matches=[];
        foreach ($pages as $row) {
            $score=0;
            foreach ($words as $word) {
                if (stripos($row['title'].' '.$row['description'],$word)===false) continue 2;
                if (stripos($row['title'],$word)!==false) $score++;
            }
            $row['slug']=basename($row['markdown'],'.markdown');
            $matches[$score][]=$row;
        }
        krsort($matches);
        $flat=[];
        foreach ($matches as $group) $flat=array_merge($flat,$group);
        outputText(json_encode(array_slice($flat,0,8),JSON_UNESCAPED_SLASHES));
    }
    if (($params->name ?? '')!=='read_wallnfloor') failure(-32602,'Unknown tool');
    $slug=$args->slug ?? null;
    if (!is_string($slug) || !preg_match('/\A[a-z0-9-]{1,160}\z/',$slug)) failure(-32602,'Invalid slug');
    foreach ($pages as $row) {
        if (basename($row['markdown'],'.markdown')!==$slug) continue;
        $text=@file_get_contents(__DIR__.'/read/'.$slug.'.markdown');
        if ($text===false) outputText('Guide unavailable',true);
        outputText($text);
    }
    outputText('Guide not found',true);
default: failure(-32601,'Method not found');
}
