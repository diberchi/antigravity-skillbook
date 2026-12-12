# 資料格式規格（以〈鳥〉`game.html` 為準）

行號為 2026-10-26 版本，僅供定位；改版後請搜尋識別字。

## 1. 關卡陣列 `ST`（`game.html:1640` 起）
每個元素是一關或一個劇情站。`id` 必須等於陣列索引（從 0 起）。

| 欄位 | 必填 | 說明 |
|---|---|---|
| `id` | ✓ | 站號 = 陣列索引 |
| `kind` | 劇情站才填 | `'story'`：沒有題目，只顯示課文 |
| `auto` | 選填 | `true` = 自動播過場（banner + 課文），不需互動 |
| `name` | ✓ | 關名（也用在 banner、關卡一覽） |
| `env` | 選填 | 光影預設名（見 `visual-audio-presets.md`），預設 `'hutong'` |
| `quest`／`obj` | 關卡必填 | 任務框標題／說明（一句話告訴學生要去哪、做什麼） |
| `prompt` | 關卡必填 | 提示菱形文字，4～8 字動詞片語（「走上前」） |
| `area` | 第一幕必填 | 活動範圍 `{x0,x1,z0,z1}`，超出出 toast；其他幕用該幕世界物件的 `R.area`／`F.area`／`WN.area`（含 `block` 禁入矩形），不必每關填 |
| `target` | 關卡必填 | `()=>THREE.Vector3`，鏡頭與提示菱形對準的點 |
| `para` | ✓ | 課文段落標籤（「第二段」） |
| `text` | ✓ | **課文原文**，不得改字；重點句用 `<em>…</em>` |
| `pre` | 選填 | 取代預設「鏡頭移向 target」的前置動畫（開窗、視角遊戲） |
| `mid` | 選填 | 讀完課文後、答題前的互動（如 `inspectCage`） |
| `dialogBtn` | 選填 | 課文對話框按鈕文字，預設「接受挑戰」 |
| `inspect` | 搭配 `mid` | 熱點陣列 `[{at:()=>Vector3, tag:'…'}]` |
| `steps` | 關卡必填 | 題目陣列；沒有此欄位 = 劇情站 |

載入後由程式自動補：`act`（幕）、`bgm`、`qn`（第幾關）、每題 `no`（連續題號）、choice 的 `pos`。**不要手寫這些**。

幕別由 `s.act=s.id<=5?1:…` 這種門檻決定，換教材要同步改門檻、`ACTS`、`ACT_WORLD`、`BGM_OF`。

## 2. 題型欄位表（`runStep`，`game.html:1890` 起）
所有題都必須有：`type`、`level`（PIRLS 層次：擷取訊息／推論／詮釋／統整／評鑑，〈鳥〉實績 10／9／17／5／4 題）、`q`、`hint`。`hint` 答錯時顯示，要指回課文線索，不可直接給答案。

| type | 專屬欄位 | 判定與注意 |
|---|---|---|
| `choice` | `options`(4 個)、`answer`(索引) | 正解位置由 `q.pos` 平均分配 A–D；選項長度要對稱（見 exam_option_principles） |
| `tf` | `answer`(true/false) | 題幹是一個完整陳述句 |
| `multi` | `options`(5～6)、`answer`(索引陣列) | 必須全中；題幹要寫「選出全部」 |
| `fill` | `sentence`（用全形 `＿` 標空格，只能 1 個）、`tiles`、`answer`(字串) | 答案必須在 `tiles` 內 |
| `match` | `cards`、`zones`、`answer`{卡→框} | `cards` 可為字串，或 `{id,label,sound}`；`sound` 為 `clip:檔名`（audio/*.mp3）或 `SND` 內函式名；卡數 = `answer` 鍵數 |
| `order` | `items`(正確順序)、`labels`[頂,底] | 3 項為宜；程式自行洗牌 |
| `slider` | （無） | 目前只用在「穠纖合度」，答對區間 38～62，起點隨機 8 或 92；換主題要改 `draw()` 與判定 |
| `imgchoice` | `options:[{img,cap}]`(4)、`answer` | 圖片放 `images/`；4 張風格一致，不可有嘲笑外表的圖 |
| `imgmatch` | `cards:[{id,img,cap}]`(4)、`zones`(2)、`answer`{框→id} | 2 張為干擾圖 |

## 3. 數量與分布基準（〈鳥〉實績）
- 4 幕、17 關、5 個劇情站（序章 + 各幕開場）、45 題（每關 2～3 題）。
- 題型要混合，同一關不連續 3 題同題型；choice 的 A–D 各約 25%。
- 體力 100，答錯 `hurt()` 扣血，歸零重玩該關；每關羽毛最多 3（`max+=3`）。
- 稱號 `GRADES=[[.9,…],[.7,…],[.45,…],[0,…]]`（羽毛占比門檻，由高到低）。

## 4. 狀態與存檔
- `G={mode,station,hp,feathers[],mistakes,totalMistakes,ko,cleared:Set,unlocked}`
- 存檔鍵 `SAVE_KEY='bird-liang-v1'`（新專案要換名）；證書紀錄鍵 `CERT_KEY`，最多 30 筆。
- 教學提示完成旗標：`localStorage['bird-tut']`。

## 5. 除錯鉤子（測試依賴它，不可刪）
`window.__bird = {G,P,K,ST,W,R,F,WN,ENV,MUSIC,AU,SND,enterStation,placeWorld,interact,showGameUI,updateHUD,setEnv,…}`。
載入完成的判斷：`#loading` 帶有 `done` class。

## 6. 模型載入與動畫實作細節（`game.html:944` 起）
- 載入：`GLTFLoader` + `MeshoptDecoder`（`three/addons/libs/meshopt_decoder.module.js`）；來源是 `window.BIRD_MODELS[name]`（base64 data URI，由 `tools/pack_models.py` 產生）；缺檔回傳 `null`，遊戲退回程式化模型，不可報錯。
- `fitModel(obj, 高度公尺, rotY)`：依包圍盒縮放到指定身高、腳底貼 y=0、水平置中，開啟 cast/receive shadow，回傳外包 Group。
- `swapIn(group, model)`：隱藏原本程式化子物件，掛上模型。
- 人形動畫：取 `animations[0]` 為走路，另一個只含骨架的 glb 提供 `Idle`（`keeper_idle.glb`，權重混合）。**骨架名稱沿用 Mixamo**：程式用 `name.replace(/^mixamorig:?/,'')` 取骨，並依賴 `LeftFoot`／`RightFoot`（找雙腳交會的站立幀）、`RightArm`／`RightForeArm`／`LeftArm`／`LeftForeArm`（`POSE` 持物姿勢，`aimBone` 以世界方向指定）。換角色時這些骨名必須存在。
- `SkinnedMesh` 要設 `frustumCulled=false`。
- 載入進度：`window.setLoad(百分比, 文字)`，模型載入各 +7。
- 預覽：`model-check.html`（每個模型縮成 1 m 高，顯示面數）；新增模型要把檔名加進它的 `files` 陣列。
