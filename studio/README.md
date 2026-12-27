# 午後窗光

**[開啟樣板](https://rolanthhuang.github.io/my_room/daylight/)**　·　[回原版家具試擺](https://rolanthhuang.github.io/my_room/)

先選場景下方的六個縮圖。高畫質模式顯示 Blender Cycles 的固定取景，可以點圖放大、拖曳查看布紋。3D 漫遊使用同一組空間和家具，切到指定的位置後可拖曳轉頭、用 WASD 或方向鍵移動、滾輪變焦。右上角的回轉按鈕能回到選定取景。數字鍵 1 到 6 切換位置。Esc 退出隱藏介面或回到圖集。

本版先完成窗邊、床品與兩張沙發。即時版用 WebGL 2 繪製預先計算的直射和間接光，布料背面、反射、極小的縫線與景深會和高畫質圖有差異。正式版的第三人稱角色尚未加入。下載 [單檔網頁](../daylight/index.html) 後可直接在支援 WebGL 2 和 DecompressionStream 的新式瀏覽器開啟。

## 比例與補景

以原始模型 abae830 的實際家具位置為準，Mochi 兩人座 192 × 99 × 77 cm，轉角單人 95 × 95 × 77 cm。兩人座座深 66 cm，座高 44 cm。單人座座深 62 cm，座高沿用同系列 44 cm 估值。單人座仍在柱子的電視側，面向床，與柱側相隔 4 cm。

床墊 188 × 152 cm，厚 34 cm，基座高 25 cm，空床面高 59 cm。窗框到最近床邊 195 cm，窗框到浴室門方向 618 cm。房寬 425 cm、層高 265 cm、柱位與未量測的家具沿用照片推估。沿用原版的胡桃木桌中心和 50 cm 桌高，桌腳底部補薄止滑墊。

鏡頭以午後模擬日照呈現，非現場日照分析。米白寢具、鼠尾草綠薄毯、盆栽、書籍、桌燈、陽台欄杆與遠景為可替換的美術補景。材質參考與授權見 [credits.txt](credits.txt)。原始室內照片未附入樣板。

## 重建樣板

在專案根目錄執行。使用 Node.js、已鎖定的 npm 套件、Blender 4.5.9 LTS、FFmpeg 和含 NumPy 的 Python 3。可將 blender 換成執行檔完整路徑。無 Metal 裝置時可加 --cpu。

```sh
npm ci --ignore-scripts
node scripts/verify-models.cjs
node studio/extract.cjs
blender -b -t 10 -noaudio --factory-startup --python-exit-code 1 -P studio/daylight.py -- --views window,all,mochi,linen,corner,detail --width 2560 --samples 72 --save
blender -b -t 10 -noaudio --factory-startup --python-exit-code 1 -P studio/daylight.py -- --views none --bake --samples 224
python3 studio/compact.py
sh studio/maps.sh
node studio/package.cjs
```

產物在 cache/preview/index.html。確認後複製到 daylight/index.html 即可發佈獨立樣板。原專案根目錄的 index.html 仍用原本的 npm run build 產生。cache/Room-Daylight.blend 保留可編輯的燈光、相機和內嵌材質，cache/audit.json 紀錄成品幾何尺寸，單位為公尺。
