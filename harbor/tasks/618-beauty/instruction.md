# 618 年中美妆大促

一家美妆零售品牌将在电商平台的 618 年中大促会场上线活动长图，面向正在比较优惠和挑选夏季彩妆的消费者。制作一张 800 × 1600 px 竖版长图，供手机端活动页浏览，评审图使用同一尺寸。先让读者看清“618”主题和预定利益点，再用清晰分区呈现三张优惠券和三款商品。主图建立夏日美妆氛围，券与商品卡片应容易区分，配对信息靠近对应对象。版式可自行安排，保证评审图上的小字清楚、对比充足。

- **画布与投放位置**：800 × 1600 px 竖版长图，用于美妆促销页面。
- **素材清单**：`/app/input/assets.json`。PNG 素材位于 `/app/input/assets/`。
- **交付文件**：`/app/output/scene.json`。

## 设计要求

- 让长图像一页有节奏的美妆活动导购。全图 19 项必需内容各呈现一次。顶部先交代 618 年中促销主题和预定利益点，主视觉带出夏日彩妆氛围；向下浏览时，三组优惠券与三款商品各自形成清楚的信息单元，读者能迅速比较优惠力度并找到对应商品。优惠信息使用深色字，商品名称和价格使用浅色字，券面与商品区域可用克制的底形或分区拉开层次。

  三张优惠券分别呈现 ¥30 满 300 可用、¥50 满 500 可用、¥80 满 800 可用。三款商品分别为夏季限定腮红 ¥39.8、柔光眼影盘 ¥59.8、美妆奢享套装 ¥99.8，并让商品名、商品图和价格一组呈现。副标题、券底和商品卡底可按版面需要添加，底形可重复使用。

- 用稳定的网格和一致的组内间距建立阅读节奏。对应的券面额与使用门槛、商品名与商品图、价格与商品名应彼此靠近；同时让每条信息明显更接近自己的对应项，避免相邻组之间产生歧义。下表列出必需内容的最低视觉尺度。

| 画面内容 | 最低字形或图像露出比例 | 最低露出面积（px²） | 最低显示高度（px） |
| --- | ---: | ---: | ---: |
| “618”主标题 | 96% | 4,600 | 70 |
| “年中大促！”副标题 | 96% | 1,200 | 35 |
| 美妆主视觉 | 85% | 76,000 | 270 |
| 预定利益点 | 96% | 15,000 | 58 |
| 三张优惠券的面额 | 各 96% | 各 450 | 各 27 |
| 三张优惠券的使用门槛 | 各 96% | 各 245 | 各 18 |
| 三款商品图 | 各 90% | 各 14,000 | 各 125 |
| 三款商品名 | 各 96% | 各 250 | 各 19 |
| 三款商品价格 | 各 96% | 各 535 | 各 24 |

- 组内间距保持紧凑：券面额与使用门槛相距不超过 90 px，商品名与价格相距不超过 90 px，商品名与对应商品图相距不超过 140 px。每项信息到正确配对对象的距离，至少比到其他同类候选项近 8 px。
- 控制素材尺寸和文件容量。JSON 文件不超过 2 MB（2,000,000 字节）；单个元素缩放后的最长边不超过 4096 px，所有元素旋转后的覆盖范围合计不超过 32,000,000 px²。

## 备注

1. **预览图生成**

   使用 `python /app/render_scene.py /app /app/output/scene.json /tmp/preview.png` 生成提交预览。

2. **验收指标计算方法**

   缩放高度按完成源图裁切后的素材高度乘以缩放系数并取整，在旋转前测量。可见面积为画布内逐像素的素材 alpha 乘以上层累计透过率后求和；可见比例为可见面积除以编辑后、画布截断前的完整图层 alpha 面积。配对距离按缩放、旋转后素材 alpha 外接矩形之间的最短欧氏距离计算，矩形相交或接触时为 0。

3. **场景 JSON 结构**

   场景 JSON 按以下 JSON Schema 描述基本字段与取值。素材配对、数量及坐标须同时满足本任务的设计要求。

   ```json
   {
     "$schema": "https://json-schema.org/draft/2020-12/schema",
     "title": "618 年中美妆大促场景",
     "type": "object",
     "required": [
       "task_id",
       "layers"
     ],
     "properties": {
       "task_id": {
         "const": "618-beauty"
       },
       "background": {
         "type": "string",
         "pattern": "^#[0-9A-Fa-f]{6}$",
         "default": "#222451"
       },
       "layers": {
         "type": "array",
         "minItems": 1,
         "maxItems": 128,
         "items": {
           "type": "object",
           "required": [
             "asset_id",
             "x",
             "y",
             "scale"
           ],
           "properties": {
             "asset_id": {
               "type": "string",
               "enum": [
                 "a_06",
                 "a_12",
                 "a_13",
                 "a_19",
                 "a_25",
                 "a_27",
                 "a_31",
                 "a_33",
                 "a_37",
                 "a_42",
                 "a_47",
                 "a_50",
                 "a_56",
                 "a_58",
                 "a_64",
                 "a_68",
                 "a_74",
                 "a_79",
                 "a_83",
                 "a_86",
                 "a_90",
                 "a_97"
               ],
               "description": "素材清单中的素材 ID。"
             },
             "x": {
               "type": "number",
               "minimum": -1600,
               "maximum": 2400,
               "description": "素材中心的横坐标，单位为画布像素，原点在左上角。"
             },
             "y": {
               "type": "number",
               "minimum": -3200,
               "maximum": 4800,
               "description": "素材中心的纵坐标，单位为画布像素，原点在左上角。"
             },
             "scale": {
               "type": "number",
               "minimum": 0.02,
               "maximum": 8,
               "description": "等比缩放系数。"
             },
             "rotation": {
               "type": "number",
               "minimum": -360,
               "maximum": 360,
               "default": 0,
               "description": "顺时针旋转角度，省略时为 0。"
             },
             "crop": {
               "$ref": "#/$defs/box",
               "description": "可选源图裁切框，格式为 [left, top, width, height]。"
             },
             "flip_x": {
               "type": "boolean",
               "description": "可选水平镜像开关。"
             },
             "tint": {
               "type": "string",
               "pattern": "^#[0-9A-Fa-f]{6}$",
               "description": "可选 RGB 颜色替换，保留源 alpha。"
             },
             "mask": {
               "$ref": "#/$defs/mask",
               "description": "可选画布坐标蒙版。"
             },
             "opacity": {
               "type": "number",
               "minimum": 0,
               "maximum": 1,
               "description": "可选图层 alpha 乘数。"
             }
           }
         },
         "description": "图层按从底到顶的顺序排列。"
       }
     },
     "$defs": {
       "box": {
         "type": "array",
         "prefixItems": [
           {
             "type": "integer",
             "minimum": 0
           },
           {
             "type": "integer",
             "minimum": 0
           },
           {
             "type": "integer",
             "minimum": 1
           },
           {
             "type": "integer",
             "minimum": 1
           }
         ],
         "minItems": 4,
         "maxItems": 4
       },
       "mask": {
         "type": "object",
         "required": [
           "shape",
           "box"
         ],
         "properties": {
           "shape": {
             "enum": [
               "ellipse",
               "rect"
             ]
           },
           "box": {
             "$ref": "#/$defs/box"
           }
         }
       }
     }
   }
   ```

   **重要：提交任务前必须逐项核验是否满足所有设计要求。**
