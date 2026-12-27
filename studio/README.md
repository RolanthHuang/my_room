# 午後窗光 · 全室漫遊

**[第一人稱漫遊](https://rolanthhuang.github.io/my_room/daylight/#first)　·　[第三人稱漫遊](https://rolanthhuang.github.io/my_room/daylight/#third)　·　[高畫質圖集](https://rolanthhuang.github.io/my_room/daylight/)**　·　[原版家具試擺](https://rolanthhuang.github.io/my_room/)

**[從房內看陽台](https://rolanthhuang.github.io/my_room/daylight/#balcony)　·　[三樓窗外](https://rolanthhuang.github.io/my_room/daylight/#outside)　·　[對街與巷口](https://rolanthhuang.github.io/my_room/daylight/#street)　·　[三樓窗外高畫質圖](https://rolanthhuang.github.io/my_room/daylight/#photo)**

走到落地窗的右半邊，跨過門檻後往左繞過曬衣架，穿過洗衣機和曬衣架之間的空間，靠近排風扇下方的外窗。也可直接選第 13 到 15 個鏡位。行走範圍到陽台外窗為止。

從床尾往窗邊走，或切換到第 7 個鏡位，回頭看玄關、衣帽架、浴室門、書桌和衣櫥。第 9 個鏡位適合看床頭和書桌，從第 11 個鏡位能看到電視、三層木架與打開的冰箱。

| 操作 | 功能 |
| --- | --- |
| 點「第一人稱」「第三人稱」或按 V | 在同一位置切換，第三人稱可看角色和家具的相對比例 |
| WASD、方向鍵或畫面箭頭 | 移動，靠牆時跟隨鏡頭自動拉近或提高 |
| 拖曳、滾輪 | 環視，調整視角或跟隨距離 |
| 點選縮圖、左右按鈕或按 [ 與 ] | 切換全部 15 個鏡位，1 至 9 和 0 直達前十個 |
| R、F、Esc | 還原取景、隱藏或顯示介面、離開沉浸模式或返回圖集 |
| 在高畫質圖上點擊、拖曳 | 放大看局部，按住拖曳可移動放大範圍 |

高畫質用 Blender Cycles 計算 15 張寬 2560 像素的固定視角。即時版用同一組模型與相機資料，保留預先計算的室內直射和多次反彈光，依視角計算材質反射。支援浮點數繪圖的裝置會額外顯示電視即時倒影、景深和接觸陰影。漫遊影像的細縫、光澤、布料和動態人物陰影會與固定渲染有差異。

[單檔網頁](../daylight/index.html) 已內嵌模型與材質，支援 WebGL 2 和 DecompressionStream 的現代瀏覽器可以離線開啟。首次切換人稱要解壓模型、準備光影。角色、移動和鏡頭控制由網頁提供，Blender 檔可編輯靜態房間、材質、燈光與 15 台相機。

## 比例與補景

以原始模型 abae830 的實際家具位置為準，Mochi 兩人座 192 × 99 × 77 cm，轉角單人 95 × 95 × 77 cm。兩人座座深 66 cm，座高 44 cm。單人座座深 62 cm，座高沿用同系列 44 cm 估值。單人座仍在柱子的電視側，面向床，與柱側相隔 4 cm。

床墊 188 × 152 cm，厚 34 cm，基座高 25 cm，空床面高 59 cm。窗框到最近床邊 195 cm，窗框到浴室門方向 618 cm。房寬 425 cm、層高 265 cm、柱位與未量測的家具沿用照片推估。沿用原版的胡桃木桌中心和 50 cm 桌高，桌腳底部補薄止滑墊。

光線模擬午後氣氛，未以現場日照校準。米白寢具、鼠尾草綠薄毯、盆栽、書籍、桌燈為可替換的美術補景。材質參考與授權見 [credits.txt](credits.txt)。版畫、茶杯、衣物、玄關織物和角色也屬美術補景。原始照片均未附入公開檔案。

落地窗外還有生活陽台。三樓、弧形採光罩、排風扇、霧面玻璃分區、洗衣機、曬衣架及街道主要輪廓依現場照片與描述重建。陽台從室內窗框到外窗約 1.94 公尺、路面低約 6.76 公尺、對街外牆距外窗約 20 公尺，都是用來對齊照片的估值。道路、巷口、透天和後排大樓為立體模型，細部經過簡化，車牌和商號均省略。原有環境圖只用於漫射照明。

角色身高約 174 cm，行走時第一人稱視線會漸變至 162 cm。移動採半徑 23.3 cm 的簡化碰撞範圍，視角起點在狹窄處會移到最近可站立處。這只用於視覺體驗。搬運、家具間距與通行請以實量為準。

## 重建全室

在專案根目錄執行。使用 Node.js、已鎖定的 npm 套件、Blender 4.5.9 LTS、FFmpeg 和含 NumPy 的 Python 3。可將 blender 換成執行檔完整路徑。無 Metal 裝置時可加 --cpu。

```sh
npm ci --ignore-scripts
node scripts/verify-models.cjs
node studio/extract.cjs
blender -b -t 10 -noaudio --factory-startup --python-exit-code 1 -P studio/daylight.py -- --views reverse,entry,desk,storage,media,threshold,all,window,corner,mochi,linen,detail,balcony,outside,street --width 2560 --samples 64 --save
blender -b -t 10 -noaudio --factory-startup --python-exit-code 1 -P studio/daylight.py -- --views none --bake --samples 256
python3 studio/compact.py
sh studio/maps.sh
blender -b cache/Room-Tour.blend --python-exit-code 1 -P studio/check.py
node studio/test-walk.mjs
node studio/package.cjs
```

產物在 cache/preview/index.html。確認後複製到 daylight/index.html 即可發佈全室漫遊。原專案根目錄的 index.html 仍用原本的 npm run build 產生。cache/Room-Tour.blend 保留可編輯的燈光、相機和內嵌材質，cache/audit.json 紀錄成品幾何尺寸，單位為公尺。
