 <img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598655639-80d071b6-0887-42f9-9e85-910099b2878d.png" width="748.8" title="" crop="0,0,1,1" id="ud61fbfbb" class="ne-image">

BUNKER MINI 2.0

AgileX Robotics Team

用户手册   V.2.0.2 2023.09

---

# **文档版本**
| 编号 | 版本 | 日期 | 修改人 | 审核人 | 备注 |
| --- | --- | --- | --- | :---: | --- |
| 1 | V1.0.0 | 2023/1/15 | 何士玉 | | 初稿 |
| 2 | V2.0.0 | 2023/3/21 | 何士玉 | | + 修改 ros 驱动 readme<br/>+ 更改 bunkermini 三视图<br/>+ 新增遥控器信息反馈<br/>+ 新增里程信息反馈<br/>+ 新增 bms 信息反馈<br/>+ 优化排版页面 |
| 3 | V2.0.1 | 2023/09/02 | 谢瑞亲 | | + 增加渲染图片<br/>+ 修改ROS包使用方法<br/>+ 文件校核 |
| 4 | V2.0.2 | 2023/09/06 | 吴忠义 | | + 更新遥控器图片<br/>+ 优化文件格式<br/>+ 航空插更新<br/>+ 更新外观尺寸图 |
| 5 | V2.0.3 | 2024/11/18 | 谢瑞亲 | | + 修正技术参数 |


---

在机器人第一次通电前，任何个人或者机构在使用设备之前必须阅读并理解这些信息。有任何相关使用的疑问都可以联系我们support@agilex.ai，必须遵守并执行本手册其他章节中的所有组装说明和指南，这一点非常重要。应特别注意与警告标志相关的文本。

---

**目录**

[文档版本1](#4ever-bi-lfcd87renzh4k1izn48)

[重要安全信息1](#4ever-bi-lck5ynxz2mum1nrkive)

[有效性和责任1](#4ever-bi-lck5ynxzo2fc7fva2ag)

[环境1](#4ever-bi-lck5ynxza9r2eug1t3q)

[检查1](#4ever-bi-lck5ynxzo69rvswwqwb)

[使用注意事项1](#4ever-bi-lck5ynxz2a4hdupdos2)

[电池注意事项1](#4ever-bi-lfhocxdfsymy5isv8i)

[使用环境注意事项1](#4ever-bi-lfhol8gledy73p4dlsh)

[安全注意事项1](#4ever-bi-lfhorhlqz3wkm84qok7)

[1 BUNKER MINI简介 Introduction1](#4ever-bi-lck6rsdzxf57mo6bwjf)

[1.1 产品列表1](#4ever-bi-lck74c5i8yrcy1esi7u)

[1.2 性能参数1](#4ever-bi-lck8a4qn8eq8g6e1knc)

[1.3 开发所需1](#4ever-bi-lck8ls6srlc60rk0s3j)

[2 基本介绍 The Basics1](#4ever-bi-lck8mr3d227gy2u3vwe)

[2.1电气接口说明1](#4ever-bi-lck8nuv9dbzr3c640jf)

[2.2 遥控说明1](#4ever-bi-lck8qcaa6skob16ygr8)

[2.3控制指令与运动说明1](#4ever-bi-lcojp9jho7pniwnvq1j)

[3 使用与开发 Getting Started1](#4ever-bi-lcojqzg9dpzzfnvbuli)

[3.1 使用与操作1](#4ever-bi-lcojrh7m0zerptxenvb)

[检查1](#4ever-bi-lcojrur6w7oaj5fko5)

[启动1](#4ever-bi-lcojskzrc5gbnbe1b9)

[关闭操作1](#4ever-bi-lcojtbljwwlt7t7yrcl)

[急停1](#4ever-bi-lcojtunvqqooscfgkq)

[遥控控制基本操作流程1](#4ever-bi-lcojufzpwfzfigmc08)

[3.2 充电1](#4ever-bi-lcolfha6dvt0snoipj5)

[充电具体操作流程如下：1](#4ever-bi-lcolfxc3cu44d94xiv)

[3.3 开发1](#4ever-bi-lcolk3upxkj5aue5a2)

[3.3.1CAN 线的连接1](#4ever-bi-lfgljill2tz5u3zuol5)

[3.3.2CAN协议说明1](#4ever-bi-lfgp1a8st990fro5e3)

[3.3.3 BUNKER MINI ROS Package 使用示1](#4ever-bi-lfgp21b06swvxsax7py)

[4. 固件升级1](#4ever-bi-ldsktiay039hsw8weldk)

[5. 产品尺寸 Product Dimensions1](#4ever-bi-lezgfvc13f3odqoh85p)

[5.1产品外形尺寸说明图1](#4ever-bi-lfho5k1l42fijug4h25)

[5.2顶部扩张支架尺寸说明图1](#4ever-bi-lfho6yhw757pu7hr4tw)

# **重要安全信息**
本手册中的信息不包含设计、安装和操作一个完整的机器人应用，也不包含所有可能对这一完整的系统的安全造成影响的周边设备。该完整的系统的设计和使用需符合该机器人安装所在国的标准和规范中确立的安全要求。 BUNKERMINI的集成商和终端客户有责任确保遵循相关国家的切实可行的法律法规，确保完整的机器人应用实例中不存在任何重大危险。这包括但不限于以下内容

## **<font style="color:#404040;">有效性和责任</font>**
+ 对完整的机器人系统做一个风险评估
+ 将风险评估定义的其他机械的附加安全设备连接在一起
+ 确认整个机器人系统的外围设备包括软件和硬件系统的设计和安装准确无误
+ 本机器人不具备一个完整的自主移动机器人具备的自动防撞、防跌落、生物接近预警等相关安全功能但不局限于上述描述，相关功能需要集成商和终端客户遵循相关规定和切实可行的法律法规进行安全评估，确保开发完成的机器人在实际应用中不存在任何重大危险和安全隐患
+ 收集技术文件中的所有的文档：包括风险评估和本手册
+ 在操作和使用设备之前已经知晓可能存在的安全风险

## **环境**
+ 首次使用，请先仔细阅读本手册，了解基本操作内容与操作规范
+ 遥控操作，选择相对空旷区域使用，车上本身是不带任何自动避障传感器
+ 在0℃~40℃的环境温度中使用
+ 如果车辆非单独定制IP防护等级，车辆防水、防尘能力为<font style="background-color:#ffffff;">IP67</font>

## **检查**
+ 确保各设备的电量充足
+ 确保车辆无明显异常
+ 检查遥控器的电池电量是否充足

## **使用注意事项**
+ 保证操作时周围区域相对空旷
+ 在视距内遥控控制
+ BUNKERMINI最大的载重为25KG，在使用时，确保有效载荷不超过25KG
+ BUNKERMINI安装外部扩展时，确认扩展的质心位置，确保在旋转中心
+ 当设备低电量报警时请及时充电
+ 请根据设备的IP防护等级在满足防护等级要求的环境中使用
+ 请勿直接推车 
+ 尾部扩展电源电流不超过 10A,总功率不超过 240W

## **电池注意事项 **
+ BUNKER MINI产品出厂时电池并不是满电状态的，具体电池电压和电量可以通过BUNKER MINI底盘尾部电压显示表显示或者通过遥控器上 vol 和 batt 显示
+ 请不要在电池使用殆尽以后再进行充电，在BUNKER MINI 遥控低电量低于15%或者尾部电压显示低于25V的情况下请及时充电
+ 静态存放条件：存储的最佳温度为-10℃~40℃，电池在不使用的情况下存放，必须是1个月左右充放电一次，然后使电池处于满电压状态进行存放，请勿将电池放入火中，或对电池加热，请勿在高温下存储电池
+ 充电：必须使用配套的锂电池专用充电器进行充电，请勿在0℃以下给电池充电，请勿使用非原厂标配的电池、电源、充电器

## **使用环境注意事项**
+ BUNKER MINI工作温度为-10℃~40℃，请勿在温度低于 -10℃、高于40℃环境中使用
+ 请勿在存在腐蚀性、易燃性气体的环境或者靠近可燃性物质的环境中使用
+ 请不要在加热器或者大型卷线电阻等发热体周围使用
+ BUNKER MINI防水防尘等级为IP67，请勿长时间泡水使用，定期检查清锈
+ 建议使用环境海拔高度不超过1000M
+ 建议使用环境昼夜温差不超过25℃
+ 定期检查和维护履带张紧轮

## **安全注意事项**
+ 使用过程有疑问，请按照相关说明手册进行或者咨询相关技术人员
+ 使用设备操作前，注意现场情况，避免误操作导致人员安全问题发生
+ 遇到紧急情况，通过拍停急停按钮，断电设备
+ 请勿未经技术支持和允许，私自改装内部设备结构
+ 当设备出现异常时，请立即停止使用，避免造成二次伤害
+ 当设备出现异常时，请联系相关技术人员，请勿擅自处理

# **1 ****<font style="color:rgb(0, 0, 0);">BUNKER MINI简介 Introduction</font>**
<font style="color:rgb(0, 0, 0);">BUNKER MINI是一款全能型行业应用的履带式底盘车。它具有操作简单灵敏，开发空间大，适应多种领域开发应用，IP67防尘防水，爬坡能力强等特点，可用于巡检勘探、救援排爆、特种拍摄、特种运输等特种机器人开发，解决机器人移动方案。</font>

## **<font style="color:rgb(0, 0, 0);">1.1 产品列表</font>**
| <font style="color:rgb(0, 0, 0);">名称</font> | <font style="color:rgb(0, 0, 0);">数量</font> |
| :---: | :---: |
| <font style="color:rgb(0, 0, 0);">BUNKER MINI机器人本体</font> | <font style="color:rgb(0, 0, 0);">x1</font> |
| <font style="color:rgb(0, 0, 0);">电池充电器(AC 220V)</font> | <font style="color:rgb(0, 0, 0);">x1</font> |
| <font style="color:rgb(0, 0, 0);">航空插头公头（4Pin） </font> | <font style="color:rgb(0, 0, 0);">x1</font> |
| <font style="color:rgb(0, 0, 0);">富斯遥控器(选配) </font> | <font style="color:rgb(0, 0, 0);">x1</font> |
| <font style="color:rgb(0, 0, 0);">USB转CAN通讯模块</font> | <font style="color:rgb(0, 0, 0);">x1</font> |


## **<font style="color:rgb(0, 0, 0);">1.2 性能参数</font>**
| 参数类型  | 项目 | 指标 |
| :---: | :---: | :---: |
| 机械参数 | 长×宽×高（mm） | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">690 x 570 x 335</font> |
| | <font style="color:rgb(0, 0, 0);">底盘离地高度（mm）</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">80</font> |
| | <font style="color:rgb(0, 0, 0);">履带宽度(mm)</font> | <font style="color:rgb(0, 0, 0);">100</font> |
| | <font style="color:rgb(0, 0, 0);">整备重量（Kg）</font> | <font style="color:rgb(0, 0, 0);">56</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">电池类型</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">锂电池</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">电池参数</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">30AH</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">动力驱动电机</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">2×350W直流有刷电机</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">转向形式</font> | <font style="background-color:#ffffff;">履带式差速转向</font> |
| | <font style="background-color:#ffffff;">驱动电机减速比</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">19.7：1</font> |
| | <font style="background-color:#ffffff;">驱动电机传感器</font> | <font style="background-color:#ffffff;">磁编1024</font> |
| 性能参数 | <font style="background-color:#ffffff;">防护等级</font> | <font style="background-color:#ffffff;">IP67</font> |
| | <font style="background-color:#ffffff;">最高速度（m/s）</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">1.0</font> |
| | <font style="background-color:#ffffff;">最小转弯半径（mm）</font> | <font style="background-color:#ffffff;">可原地转弯</font> |
| | <font style="background-color:#ffffff;">最大爬坡能力（°）</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">30°</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">最大越障</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">115mm</font> |
| | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">履带接地长度（mm</font><font style="background-color:#ffffff;">）</font> | <font style="color:rgb(0, 0, 0);background-color:#ffffff;">410</font> |
| | <font style="color:rgb(0, 0, 0);">最大续航时间（h）</font> | 2 |
| | <font style="color:rgb(0, 0, 0);">最大行程(km)</font> | 7KM |
| | <font style="color:rgb(0, 0, 0);">充电时间（h）</font> | 3 |
| | <font style="color:rgb(0, 0, 0);">工作温度（℃） </font> | -10~40℃ |
| 控制参数 | 控制模式 | 遥控控制<br/>指令控制模式 |
| | 遥控器 | 2.4G/遥控距离 50M |
| | 通讯接口 | CAN |


## **<font style="color:rgb(0, 0, 0);">1.3 开发所需</font>**
<font style="color:rgb(0, 0, 0);">BUNKER MINI出厂配置FS遥控器，用户可以通过遥控控制BUNKER MINI移动机器人底盘，完成移动和旋转操作；BUNKER MINI配备了CAN接口，用户可通过CAN接口进行二次开发。</font>

# **<font style="color:rgb(0, 0, 0);">2 基本介绍 The Basics</font>**
<font style="color:rgb(0, 0, 0);">本部分内容将会对BUNKER MINI移动机器人底盘作一个基本的介绍，便于用户和开发者对于BUNKER MINI底盘有一个基本的认识。</font>

## **<font style="color:rgb(0, 0, 0);">2.1电气接口说明</font>**
<font style="color:rgb(0, 0, 0);">尾部电气接口如图2.1所示，其中Q1为急停开关，Q2电源开关，Q3为电源显示交互，Q4为充电接口，Q5为CAN和24V电源航空接口。</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598450661-957e932d-9be4-4fd3-8893-9e2128b7d73e.png" width="1189" title="" crop="0,0,1,1" id="u224528bb" class="ne-image">

<font style="color:rgb(0, 0, 0);">图2.1尾部电气接口</font>

<font style="color:rgb(0, 0, 0);">Q5的通讯及电源接口定义如图2-2所示。</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598450562-c5bae2ef-2a38-49ac-b2c7-1fd45cb99dd7.png" width="274" title="" crop="0,0,1,1" id="ud77639e6" class="ne-image">

| 引脚编号 | 引脚类型 | 功能及定义 | <font style="color:#404040;background-color:#ffffff;">备注</font> |
| :---: | :---: | :---: | :---: |
| 1 | 电源 | VCC | <font style="color:rgb(0, 0, 0);">电源正，电压范围24~29V, 负载电流不能超过10A</font> |
| 2 | 电源 | GND | <font style="color:#404040;background-color:#ffffff;">电源负</font> |
| 3 | CAN | CAN_H | <font style="color:#404040;background-color:#ffffff;">CAN总线高</font> |
| 4 | CAN | CAN_L | <font style="color:#404040;background-color:#ffffff;">CAN总线低</font> |


<font style="color:rgb(0, 0, 0);">图 2.2 尾部航空扩展接口引脚定义图</font>

## **<font style="color:rgb(0, 0, 0);">2.2 遥控说明</font>**
<font style="color:rgb(0, 0, 0);">富斯遥控器为BUNKER MINI产品选配配件，客户可根据实际需求选配，使用遥控器可以轻松控制BUNKER MINI通用机器人底盘，在本产品中我们采用左手油门的设计。其定义及其功能可参考图2.3。按键的功能定义为：SWA、SWD暂时未被启用，其中SWB为控制模式选择按钮，拨至最上方为指令控制模式，拨至中间为遥控控制模式，SWC为车灯模式按钮，拨至最上方为车灯常开模式，拨至中间为车运动时车灯打开模式，拨至最下方为车灯常闭模式。S1为油门按钮，控制BUNKER MINI前进和后退；S2控制旋转，POWER为电源按钮，同时按住即可开机 , 需要</font>**<font style="color:rgb(0, 0, 0);">注意：遥控器开机时SWA、SWB、SWC，SWD都需要处于最上。</font>**

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598450555-b86c8165-0459-4d35-979b-e3101a4d5004.png" width="781" title="" crop="0,0,1,1" id="u2d6203ae" class="ne-image">

<font style="color:rgb(0, 0, 0);">图2.3 富斯遥控器按键示意图</font>

**<font style="color:rgb(35, 31, 32);">遥控界面说明：</font>**

<font style="color:rgb(35, 31, 32);">bunker</font><font style="color:rgb(35, 31, 32);">: 车型</font>

<font style="color:rgb(35, 31, 32);">Vol: 电池电压</font>

<font style="color:rgb(35, 31, 32);">Car: 底盘状态（Normal：正常 Error：异常）</font>

<font style="color:rgb(35, 31, 32);">Batt: 底盘电量百分比</font>

<font style="color:rgb(35, 31, 32);">P:驻车</font>

<font style="color:rgb(35, 31, 32);">Remoter: 遥控器电量</font>

<font style="color:rgb(35, 31, 32);">Fault Code: 错误信息 （表示211 ID中的</font><font style="color:rgb(0, 0, 0);">byte [5]</font><font style="color:rgb(35, 31, 32);">）</font>

## **<font style="color:rgb(0, 0, 0);">2.3控制指令与运动说明</font>**
<font style="color:rgb(0, 0, 0);">我们将地面移动车辆根据ISO8855标准建立如图2.4的坐标参考系。</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598450804-8c449e77-0eff-4155-88b5-20580875cdef.png" width="988" title="" crop="0,0,1,1" id="uc002f1d5" class="ne-image"><img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598450821-9327f09a-2703-4a67-be4d-c96cc4aa02bc.png" width="247" title="" crop="0,0,1,1" id="ue7d48bb4" class="ne-image">

<font style="color:rgb(0, 0, 0);">图2.4车身参考系示意图</font>

<font style="color:rgb(0, 0, 0);">正如2.4所展示的，BUNKER MINI车体与建立的参考坐标系X轴为平行状态。 在遥控器控制模式下，遥控器摇杆S1往前推动则为往X正方向运动，S1往后推动则往X负方向运动，S1推动至最大值时，往X正方向运动速度最大，S1推动至最小值时，往X方向负方向运动速度最大；遥控器摇杆S2左右控制车体的旋转运动，S2往左推动车体则由X轴正方向往Y轴正方向旋转，S2往右推动车体则由X轴正方向往Y轴负方向旋转，S2往左推动至最大值时，逆时针方向旋转线速度最大，S2往右推动至最大值时，顺时针旋转线运动速度最大。 在控制指令模式下，线速度的正值表示往X轴正方向运动，线速度的负值表示往X轴负方向运动；角速度的正值表示车体由X轴正方向往Y轴正方向运动，角速度的负值表示车体由X轴正方向往Y轴负方向运动。</font>

# **<font style="color:rgb(0, 0, 0);">3 使用与开发 Getting Started</font>**
<font style="color:rgb(0, 0, 0);">本部分主要介绍BUNKER MINI平台的基本操作与使用，介绍如何通过外部CAN口，通过CAN总线协议来对车体进行二次开发。</font>

## **<font style="color:rgb(0, 0, 0);">3.1 使用与操作</font>**
### **<font style="color:rgb(0, 0, 0);">检查</font>**
+ <font style="color:rgb(0, 0, 0);">检查车体状态。检查车体是否有明显异常；如有，请联系售后支持</font>
+ <font style="color:rgb(0, 0, 0);">检查急停开关状态。确认尾部Q1急停按钮处于释放状态</font>
+ <font style="color:rgb(0, 0, 0);">初次使用时确认尾部电气面板中Q2（电源开关）是否被按下，如按下，请按下后释放，确保其处于释放状态</font>

### **<font style="color:rgb(0, 0, 0);">启动</font>**
+ <font style="color:rgb(0, 0, 0);">按下电源开关(电气面板中Q2)，正常情况下，电源开关的灯会亮起，电压表正常显示电池电压</font>
+ <font style="color:rgb(0, 0, 0);">检查电池电压，如电压大于25V，表示电池电压正常，若电压小于25V，则电量低，请充电</font>

### **<font style="color:rgb(0, 0, 0);">关闭操作</font>**
+ <font style="color:rgb(0, 0, 0);">按下电源开关，即可切断电源；</font>

### **<font style="color:rgb(0, 0, 0);">急停</font>**
+ <font style="color:rgb(0, 0, 0);">按下BUNKER MINI车体尾部的急停开关即可</font>
+ <font style="color:rgb(0, 0, 0);">解除急停需要顺时针旋转，然后按下遥控器背面的 key1 按钮</font>

### **<font style="color:rgb(0, 0, 0);">遥控控制基本操作流程</font>**
+ <font style="color:rgb(0, 0, 0);">正常启动BUNKER MINI机器人底盘后，启动遥控器，将控制模式选择为遥控控制模式，即可通过遥控器控制BUNKER MINI平台运动。</font>

## **<font style="color:rgb(0, 0, 0);">3.2 充电</font>**
+ <font style="color:rgb(0, 0, 0);">BUNKER MINI产品默认随车配备一个标准充电器，可满足客户的充电需求</font>

### **<font style="color:rgb(0, 0, 0);">充电具体操作流程如下：</font>**
<font style="color:rgb(0, 0, 0);">1、确保BUNKER MINI底盘处于停机断电状态。</font>

<font style="color:rgb(0, 0, 0);">2、充电前请确认尾部电气控制台中Q2(电源开关)处于关闭状态；</font>

<font style="color:rgb(0, 0, 0);">3、将充电器的插头插入车尾电气控制面板中Q4充电接口</font>

<font style="color:rgb(0, 0, 0);">4、将充电器连接电源，将充电器开关打开，即可进入充电状态。 5、默认充电时，底盘没有指示灯，具体是否正在充电需要看充电器的状态指示</font><font style="color:rgb(0, 0, 0);">。</font>

## **<font style="color:rgb(0, 0, 0);">3.3 开发</font>**
### **3.3.1CAN 线的连接**
<font style="color:rgb(0, 0, 0);">BUNKER MINI随车发货提供了一个航空插头公头如图3.1，线的定义黄色为CANH、蓝色为CANL、红色为电源正、黑色为电源负。</font>

**<font style="color:rgb(0, 0, 0);">注意：当前BUNKER MINI版本对外扩展接口仅尾部接口开放。此版本中电源最大可提供10A的电流。</font>**

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598451345-062e5b0e-709c-4ea1-9816-8bf3395960b6.png" width="695" title="" crop="0,0,1,1" id="u4b3889b9" class="ne-image">

<font style="color:rgb(0, 0, 0);">图 3.1 航空插头示意图</font>

### 3.3.2CAN协议说明
<font style="color:rgb(0, 0, 0);">BUNKER MINI产品针对用户的开发提供了CAN接口，用户可通过该接口对车体进行指令控制。BUNKER MINI产品中CAN通信标准采用的是CAN2.0B标准，通讯波特率为500K，报文格式采用MOTOROLA格式。通过外部CAN总线接口可以控制底盘的移动的线速度以及旋转的角速度；BUNKER MINI会实时反馈当前的运动状态信息以及BUNKER MINI底盘的状态信息等。协议包含系统状态回馈帧、运动控制回馈帧、控制帧，协议内容具体如下： 系统状态回馈指令包含了当前车体状态回馈、控制模式状态回馈、电池电压回馈以及故障回馈，协议内容如表3.1所示：</font>

<font style="color:rgb(0, 0, 0);">表格 3.1 BUNKER MINI底盘系统状态回馈帧</font>

| <font style="color:rgb(0, 0, 0);">指令名称</font> | <font style="color:rgb(0, 0, 0);">系统状态回馈指令</font> | | | |
| :---: | :---: | --- | --- | --- |
| <font style="color:rgb(0, 0, 0);">发送节点</font> | <font style="color:rgb(0, 0, 0);">接收节点</font> | <font style="color:rgb(0, 0, 0);">ID</font> | <font style="color:rgb(0, 0, 0);">周期（ms）</font> | <font style="color:rgb(0, 0, 0);">接收超时(ms)</font> |
| <font style="color:rgb(0, 0, 0);">线控底盘</font> | <font style="color:rgb(0, 0, 0);">决策控制单元</font> | <font style="color:rgb(0, 0, 0);">0x211</font> | <font style="color:#404040;">20ms</font> | <font style="color:#222328;">无</font> |
| <font style="color:rgb(0, 0, 0);">数据长度</font> | <font style="color:rgb(0, 0, 0);">0x08</font> | | | |
| <font style="color:rgb(0, 0, 0);">位置</font> | <font style="color:rgb(0, 0, 0);">功能</font> | <font style="color:rgb(0, 0, 0);">数据类型</font> | <font style="color:rgb(0, 0, 0);">说明</font> | |
| <font style="color:rgb(0, 0, 0);">byte [0]</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">当前车体状态</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">unsigned int8</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">0x00 系统正常</font> | |
| | | | <font style="color:rgb(0, 0, 0);">0x01 紧急停车模式</font> | |
| | | | <font style="color:rgb(0, 0, 0);">0x02 系统异常</font> | |
| <font style="color:rgb(0, 0, 0);">byte [1]</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">模式控制</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">unsigned int8</font><br/><font style="color:rgb(0, 0, 0);"></font><br/><font style="color:rgb(0, 0, 0);"></font> | <font style="color:rgb(0, 0, 0);">0x00 待机模式         </font> | |
| | | | <font style="color:rgb(0, 0, 0);">0x01 CAN指令控制模式</font> | |
| | | | <font style="color:rgb(0, 0, 0);">0x03 遥控模式</font> | |
| <font style="color:rgb(0, 0, 0);">byte [2]</font> | <font style="color:rgb(0, 0, 0);">电池电压高八位</font> | <font style="color:rgb(0, 0, 0);">unsigned int16</font> | <font style="color:rgb(0, 0, 0);">实际电压X 10 (精确到0.1V)</font> | |
| <font style="color:rgb(0, 0, 0);">byte [3]</font> | <font style="color:rgb(0, 0, 0);">电池电压低八位</font> | | | |
| <font style="color:rgb(0, 0, 0);">byte [4]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | <font style="color:rgb(0, 0, 0);">--</font> | <font style="color:rgb(0, 0, 0);">0×00</font> | |
| <font style="color:rgb(0, 0, 0);">byte [5]</font> | <font style="color:rgb(0, 0, 0);">故障信息</font> | <font style="color:rgb(0, 0, 0);">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">详见故障信息说明表</font> | |
| <font style="color:rgb(0, 0, 0);">byte [6]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0×00</font> | |
| <font style="color:rgb(0, 0, 0);">byte [7]</font> | <font style="color:rgb(0, 0, 0);">计数校验</font> | <font style="color:rgb(0, 0, 0);">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">0~255循环计数，每发送一条指令计数加一次</font> | |


<font style="color:rgb(0, 0, 0);">表格 3.2 故障信息说明表</font>

| <font style="color:rgb(0, 0, 0);">故障信息说明</font> | | |
| :---: | --- | --- |
| <font style="color:rgb(0, 0, 0);">字节</font> | <font style="color:rgb(0, 0, 0);">位</font> | <font style="color:rgb(0, 0, 0);">含义</font> |
| <font style="color:rgb(0, 0, 0);">byte [5]</font> | <font style="color:rgb(0, 0, 0);">bit [0]</font> | 电池欠压故障（10%） |
| | <font style="color:rgb(0, 0, 0);">bit [1]</font> | <font style="color:#222328;">电池欠压警告（15%）</font> |
| | <font style="color:rgb(0, 0, 0);">bit [2]</font> | <font style="color:rgb(0, 0, 0);">遥控器失联保护（0：正常，1：遥控器失联）</font> |
| | <font style="color:rgb(0, 0, 0);">bit [3]</font> | <font style="color:rgb(0, 0, 0);">预留，默认0</font> |
| | <font style="color:rgb(0, 0, 0);">bit [4]</font> | <font style="color:rgb(0, 0, 0);">驱动2通讯故障(0：无故障，1：故障)</font> |
| | <font style="color:rgb(0, 0, 0);">bit [5]</font> | <font style="color:rgb(0, 0, 0);">驱动3通讯故障(0：无故障，1：故障) </font> |
| | <font style="color:rgb(0, 0, 0);">bit [6]</font> | <font style="color:rgb(0, 0, 0);">预留，默认0</font> |
| | <font style="color:rgb(0, 0, 0);">bit [7]</font> | <font style="color:rgb(0, 0, 0);background-color:#FFFFFF;">急停（0：正常 ， 1：触发急停）</font> |


<font style="color:rgb(0, 0, 0);">运动控制回馈帧指令包含了当前车体的运动线速度、运动角速度回馈，协议具体内容如表3.3所示。</font>

<font style="color:rgb(0, 0, 0);">表格 3.3 运动控制回馈帧</font>

| <font style="color:#404040;">指令名称 </font> | <font style="color:#404040;">运动控制回馈指令</font> | | | |
| :---: | :---: | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接 收 节 点 </font> | <font style="color:rgb(35, 31, 32);">ID </font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">线控底盘</font> | <font style="color:rgb(35, 31, 32);">决策控制单元</font> | <font style="color:rgb(35, 31, 32);">0x221</font> | <font style="color:rgb(35, 31, 32);">20ms</font> | <font style="color:rgb(35, 31, 32);">无</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x08</font> |  |  | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | <font style="color:rgb(35, 31, 32);">数据类型</font> | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[1]</font> | <font style="color:rgb(35, 31, 32);">移动速度高八位</font><br/><font style="color:rgb(35, 31, 32);">移动速度低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | <font style="color:rgb(35, 31, 32);">实际速度X 1000 (单位0.001m/s)</font> | |
| <font style="color:rgb(35, 31, 32);">byte [2]</font><br/><font style="color:rgb(35, 31, 32);">byte [3]</font> | <font style="color:rgb(35, 31, 32);">转角高八位</font><br/><font style="color:rgb(35, 31, 32);">转角低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | <font style="color:rgb(35, 31, 32);">实际内转角X 100 (单位0.01°)</font> | |
| | | | | |
| <font style="color:rgb(35, 31, 32);">byte [4]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |
| <font style="color:rgb(35, 31, 32);">byte [5]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |
| <font style="color:rgb(35, 31, 32);">byte [6]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |
| <font style="color:rgb(35, 31, 32);">byte [7]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |


<font style="color:rgb(0, 0, 0);">模式设定帧用于设定终端的控制接口，其具体协议内容如表3.4 所示</font>

<font style="color:rgb(0, 0, 0);">表格 3.4 控制模式设定帧</font>

| <font style="color:#404040;">指令名称	 </font> | <font style="color:#404040;">控制指令</font> | | | |
| --- | :---: | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接收节点</font> | <font style="color:rgb(35, 31, 32);">ID</font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">决策控制单元</font> | <font style="color:rgb(35, 31, 32);">底盘节点</font> | <font style="color:rgb(35, 31, 32);">0x421</font> | <font style="color:rgb(35, 31, 32);">无</font> | <font style="color:rgb(35, 31, 32);">无</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x01</font> | | | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | 数据类型 | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font> | <font style="color:rgb(35, 31, 32);">控制模式</font> | <font style="color:rgb(35, 31, 32);">unsigned int8</font> | <font style="color:rgb(35, 31, 32);">0x00 待机模式</font><br/><font style="color:rgb(35, 31, 32);">0x01</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">CAN指令模式   </font><br/><font style="color:rgb(35, 31, 32);">上电默认进入待机模式</font> | |


**<font style="color:rgb(0, 0, 0);">注[1]控制模式说明</font>**<font style="color:rgb(0, 0, 0);"> BUNKER MINI在遥控器不上电的情况下，控制模式默认是待机模式，需要切换到指令模式才能发送运动控制指令。若打开遥控器，遥控器拥有最高权限，可以屏蔽指令的控制。当遥控器切换到指令模式时，还是需要先发送控制模式设定指令才能响应速度指令。</font>

运动控制帧包含了线速度控制指令、转角控制指令，其具体协议内容如 3.5 所示：

<font style="color:rgb(0, 0, 0);">表格 3.5 运动控制指令控制帧</font>

| <font style="color:#404040;">指令名称</font> | <font style="color:#404040;">控制指令</font> | | | |
| :---: | :---: | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接收节点</font> | <font style="color:rgb(35, 31, 32);">ID</font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">决策控制单元</font> | <font style="color:rgb(35, 31, 32);">底盘节点</font> | <font style="color:rgb(35, 31, 32);">0x111</font> | <font style="color:rgb(35, 31, 32);">20ms</font> | <font style="color:rgb(35, 31, 32);">500ms</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x08</font> | | | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | 数据类型 | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[1]</font> | <font style="color:rgb(35, 31, 32);">线速度高八位</font><br/><font style="color:rgb(35, 31, 32);">线速度低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | <font style="color:rgb(35, 31, 32);">车体行进速度，</font><font style="color:rgb(35, 31, 32);">单位mm/s，值域（-1300,1300）</font> | |
| <font style="color:rgb(35, 31, 32);">byte [2]</font><br/><font style="color:rgb(35, 31, 32);">byte [3]</font> | <font style="color:rgb(0, 0, 0);">角速度高八位</font><br/><font style="color:rgb(0, 0, 0);">角速度低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | <font style="color:rgb(0, 0, 0);">车体旋转角速度，单位0.001rad/s, 值域[-2000,2000]</font> | |
| | | | | |
| <font style="color:rgb(0, 0, 0);">byte [4]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0x00</font> | |
| <font style="color:rgb(0, 0, 0);">byte [5]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0x00</font> | |
| <font style="color:rgb(0, 0, 0);">byte [6]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0x00</font> | |
| <font style="color:rgb(0, 0, 0);">byte [7]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0x00</font> | |


示例数据，以下数据仅供测试使用(测试前需要先把控制模式设定在指令模式

1. <font style="color:rgb(0, 0, 0);">小车以0.15/S的速度前进</font>

| <font style="color:#222328;background-color:#ffffff;">byte [0]</font> | <font style="color:#222328;background-color:#ffffff;">byte [1]</font> | <font style="color:#222328;background-color:#ffffff;">byte [2]</font> | <font style="color:#222328;background-color:#ffffff;">byte [3]</font> | <font style="color:#222328;background-color:#ffffff;">byte [4]</font> | <font style="color:#222328;background-color:#ffffff;">byte [5]</font> | <font style="color:#222328;background-color:#ffffff;">byte [6]</font> | <font style="color:#222328;background-color:#ffffff;">byte [7]</font> |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x96</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> |


<font style="color:#222328;background-color:#ffffff;">2. 小车转向10°</font>

| <font style="color:#222328;background-color:#ffffff;">byte [0]</font> | <font style="color:#222328;background-color:#ffffff;">byte [1]</font> | <font style="color:#222328;background-color:#ffffff;">byte [2]</font> | <font style="color:#222328;background-color:#ffffff;">byte [3]</font> | <font style="color:#222328;background-color:#ffffff;">byte [4]</font> | <font style="color:#222328;background-color:#ffffff;">byte [5]</font> | <font style="color:#222328;background-color:#ffffff;">byte [6]</font> | <font style="color:#222328;background-color:#ffffff;">byte [7]</font> |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x00</font> | <font style="color:#222328;background-color:#ffffff;">0x03</font> | <font style="color:#222328;background-color:#ffffff;">0xe8</font> |


<font style="color:rgb(0, 0, 0);">状态置位帧用于清除系统错误，其具体协议内容如表3.6所示。</font>

<font style="color:rgb(0, 0, 0);">表格 3.6状态置位帧</font>

| <font style="color:#404040;">指令名称	 控制指令</font> | | | | |
| --- | --- | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接收节点</font> | <font style="color:rgb(35, 31, 32);">ID</font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">决策控制单元</font> | <font style="color:rgb(35, 31, 32);">底盘节点</font> | <font style="color:rgb(35, 31, 32);">0x441</font> | <font style="color:rgb(35, 31, 32);">无</font> | <font style="color:rgb(35, 31, 32);">无</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x01</font> | | | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | 数据类型 | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font> | <font style="color:rgb(35, 31, 32);">错误清除指令</font> | <font style="color:rgb(35, 31, 32);">unsigned int8</font> | <font style="color:rgb(35, 31, 32);">0x00 清除全部非严重故障</font><br/><font style="color:rgb(35, 31, 32);">0x01清除 2 号电机错误</font><br/><font style="color:rgb(35, 31, 32);">0x02 清除 3 号电机错误</font> | |


<font style="color:rgb(0, 0, 0);">除了底盘的状态信息会进行反馈以外，底盘反馈的信息还包括电机数据和传感器数据</font>

<font style="color:rgb(0, 0, 0);">表格 3.7 电机转速电流位置信息反馈</font>

| <font style="color:#404040;">指令名称	 电机驱动器高速信息反馈帧</font> | | | | |
| --- | --- | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接收节点</font> | <font style="color:rgb(35, 31, 32);">ID</font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">线控底盘</font> | <font style="color:rgb(35, 31, 32);">决策控制单元</font> | <font style="color:rgb(35, 31, 32);">0x252~0x253</font> | <font style="color:rgb(35, 31, 32);">20ms</font> | <font style="color:rgb(35, 31, 32);">无</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x08</font> | | | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | <font style="color:rgb(35, 31, 32);">数据类型</font> | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[1]</font> | <font style="color:rgb(35, 31, 32);">电机转速高八位</font><br/><font style="color:rgb(35, 31, 32);">电机转速低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | 电机当前转速 单位RPM | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[2]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[3]</font> | <font style="color:rgb(35, 31, 32);">电机电流高八位</font><br/><font style="color:rgb(35, 31, 32);">电机电流低八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | 电机当前电流 单位0.1A | |
| <font style="color:rgb(35, 31, 32);">byte </font><font style="color:rgb(35, 31, 32);">[4] </font><br/><font style="color:rgb(35, 31, 32);">byte </font><font style="color:rgb(35, 31, 32);">[5]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[6]</font><br/><font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[7]</font> | <font style="color:rgb(35, 31, 32);">位置最高位</font><br/><font style="color:rgb(35, 31, 32);">位置次高位</font><br/><font style="color:rgb(35, 31, 32);">位置次低位</font><br/><font style="color:rgb(35, 31, 32);">位置最低位</font> | <font style="color:rgb(35, 31, 32);">signed int32</font> | 电机当前位置 单位：脉冲数 | |


表格 3.8 电机温度电压及状态反馈

| <font style="color:#404040;">指令名称</font> | <font style="color:#404040;">电机驱动器低速信息反馈帧</font> | | | |
| :---: | :---: | --- | --- | --- |
| <font style="color:rgb(35, 31, 32);">发送节点</font> | <font style="color:rgb(35, 31, 32);">接 收 节 点 </font> | <font style="color:rgb(35, 31, 32);">ID </font> | <font style="color:rgb(35, 31, 32);">周期（ms）</font> | <font style="color:rgb(35, 31, 32);">接收超时(ms)</font> |
| <font style="color:rgb(35, 31, 32);">线控底盘</font> | <font style="color:rgb(35, 31, 32);">策控制单元</font> | <font style="color:rgb(35, 31, 32);">0x262~0x263</font> | <font style="color:rgb(35, 31, 32);">20ms</font> | <font style="color:rgb(35, 31, 32);">无</font> |
| <font style="color:rgb(35, 31, 32);">数据长度</font> | <font style="color:rgb(35, 31, 32);">0x08</font> |  |  | |
| <font style="color:rgb(35, 31, 32);">位置</font> | <font style="color:rgb(35, 31, 32);">功能</font> | <font style="color:rgb(35, 31, 32);">数据类型</font> | <font style="color:rgb(35, 31, 32);">说明</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[0]</font> | <font style="color:rgb(35, 31, 32);">驱动器电压高八位</font> | <font style="color:rgb(35, 31, 32);">unsigned int16</font> | <font style="color:rgb(35, 31, 32);">当前驱动器电压 单位0.1V</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[1]</font> | <font style="color:rgb(35, 31, 32);">驱动器电压低八位</font> | | | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[2]</font> | <font style="color:rgb(35, 31, 32);">驱动器温度高八位</font> | <font style="color:rgb(35, 31, 32);">signed int16</font> | <font style="color:rgb(35, 31, 32);">单位1℃</font> | |
| <font style="color:rgb(35, 31, 32);">byte</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">[3]</font> | <font style="color:rgb(35, 31, 32);">驱动器温度低八位</font> | | | |
| <font style="color:rgb(35, 31, 32);">byte [4]</font> | <font style="color:rgb(35, 31, 32);">电机温度</font> | <font style="color:rgb(35, 31, 32);">signed int8</font> | <font style="color:rgb(35, 31, 32);">单位 1℃</font> | |
| <font style="color:rgb(35, 31, 32);">byte [5]</font> | <font style="color:rgb(35, 31, 32);">驱动器状态</font> | <font style="color:rgb(35, 31, 32);">unsigned int8</font> | <font style="color:rgb(35, 31, 32);">详见表 3.9</font> | |
| <font style="color:rgb(35, 31, 32);">byte [6]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |
| <font style="color:rgb(35, 31, 32);">byte [7]</font> | <font style="color:rgb(35, 31, 32);">保留</font> | <font style="color:rgb(35, 31, 32);">-</font> | <font style="color:rgb(35, 31, 32);">0X00</font> | |


表格 3.9 驱动器状态

| 字节 | 位 | 含义 |
| :---: | :---: | :---: |
| byte[5] | bit[0] | <font style="color:rgb(35, 31, 32);">电源电压是否过低</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：正常</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：过低</font><font style="color:rgb(35, 31, 32);">）</font> |
| | bit[1] | <font style="color:rgb(35, 31, 32);">电机是否过温</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：正常</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：过温</font><font style="color:rgb(35, 31, 32);">）   </font> |
| | bit[2] | <font style="color:rgb(35, 31, 32);">驱动器是否过流</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：正常</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：过流</font><font style="color:rgb(35, 31, 32);">）</font> |
| | bit[3] | <font style="color:rgb(35, 31, 32);">驱动器是否过温</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：正常</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：过温</font><font style="color:rgb(35, 31, 32);">）</font> |
| | bit[4] | <font style="color:rgb(35, 31, 32);">传感器状态（0：正常 1：异常）</font> |
| | bit[5] | <font style="color:rgb(35, 31, 32);">驱动器错误状态</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：正常</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：错误</font><font style="color:rgb(35, 31, 32);">）</font> |
| | bit[6] | <font style="color:rgb(35, 31, 32);">驱动器使能状态</font><font style="color:rgb(35, 31, 32);">（</font><font style="color:rgb(35, 31, 32);">0</font><font style="color:rgb(35, 31, 32);">：使能</font><font style="color:rgb(35, 31, 32);"> </font><font style="color:rgb(35, 31, 32);">1</font><font style="color:rgb(35, 31, 32);">：失能</font><font style="color:rgb(35, 31, 32);">）</font> |
| | bit[7] | <font style="color:rgb(35, 31, 32);">保留</font> |


表格 3.10里程计反馈帧

| 指令名称 | 里程计信息反馈 | | | |
| :---: | :---: | --- | --- | --- |
| 发送节点 | 接收节点 | id | 周期（ms） | 接收超时（ms） |
| 线控底盘 | 决策控制单元 | 0×311 | 20ms | 无 |
| 数据长度 | 0×08 | | | |
| 字节 | 描述 | 数据类型 | 说明 | |
| <font style="color:#404040;">byte [0]</font><br/><font style="color:#404040;">byte [1]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[2]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[3]</font> | <font style="color:rgb(0, 0, 0);">左轮里程计最高位 左轮里程计次高位 左轮里程计次低位 左轮里程计最低位</font> | <font style="color:rgb(0, 0, 0);">signed int32</font> | <font style="color:rgb(0, 0, 0);">底盘左轮里程计反馈， 单位：mm</font> | |
| | | | | |
| | | | | |
| <font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[4]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[5]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[6]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[7]</font> | <font style="color:rgb(0, 0, 0);">右轮里程计最高位 右轮里程计次高位 右轮里程计次低位 右轮里程计最低位</font> | <font style="color:rgb(0, 0, 0);">signed int32</font> | <font style="color:rgb(0, 0, 0);">底盘右轮里程计反馈， 单位：mm</font> | |
| | | | | |


<font style="color:rgb(0, 0, 0);">表格 3.11 遥控器信息反馈</font>

| <font style="color:#404040;">指令名称	 </font><font style="color:rgb(0, 0, 0);">遥控器信息反馈</font> | | | | |
| --- | --- | --- | --- | --- |
| <font style="color:#404040;">发送节点</font> | <font style="color:#404040;">接收节点</font> | <font style="color:#404040;">ID</font> | <font style="color:#404040;">周期（ms）</font> | <font style="color:#404040;">接收超时(ms)</font> |
| <font style="color:#404040;">线控底盘</font> | <font style="color:#404040;">决策控制单元</font> | <font style="color:#404040;">0x241</font> | <font style="color:#404040;">20ms</font> | <font style="color:#404040;">无</font> |
| <font style="color:#404040;">数据长度</font> | <font style="color:#404040;">0x08</font> | | | |
| <font style="color:#404040;">位置</font> | <font style="color:#404040;">功能</font> | <font style="color:#404040;">数据类型</font> | <font style="color:#404040;">说明</font> | |
| <font style="color:#404040;">byte [0]</font> | <font style="color:rgb(0, 0, 0);">遥控SW反馈</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">bit[0-1]: SWA ：2-上档 3-下档</font><br/><font style="color:#404040;">bit[2-3]: SWB：2-上</font>档 1-中档 3-下档bit[4-5]: SWC：2-上档 1-中档 3-下档bit[6-7]: SWD：2-上档 3-下档 | |
| <font style="color:#404040;">byte [1]</font> | <font style="color:rgb(0, 0, 0);">右边拨杆左右</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">值域：[-100,100] </font> | |
| <font style="color:#404040;">byte [2]</font> | <font style="color:rgb(0, 0, 0);">右边拨杆上下</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">值域：[-100,100]</font> | |
| <font style="color:#404040;">byte [3]</font> | <font style="color:rgb(0, 0, 0);">左边拨杆上下</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">值域：[-100,100]</font> | |
| <font style="color:#404040;">byte [4]</font> | <font style="color:rgb(0, 0, 0);">左边拨杆左右</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">值域：[-100,100]</font> | |
| <font style="color:#404040;">byte [5]</font> | <font style="color:rgb(0, 0, 0);">左边旋钮VRA</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">值域：[-100,100]</font> | |
| <font style="color:#404040;">byte [6]</font> | <font style="color:rgb(0, 0, 0);">保留</font> | -- | <font style="color:rgb(0, 0, 0);">0x00</font> | |
| <font style="color:#404040;">byte [7]</font> | <font style="color:rgb(0, 0, 0);">计数校验</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:rgb(0, 0, 0);">0-255循环计数</font> | |


表格 3.12 电池BMS数据反馈

| <font style="color:#404040;">指令名称	 BMS数据反馈</font> | | | | |
| --- | --- | --- | --- | --- |
| <font style="color:#404040;">发送节点</font> | <font style="color:#404040;">接收节点</font> | <font style="color:#404040;">ID</font> | <font style="color:#404040;">周期（ms）</font> | <font style="color:#404040;">接收超时(ms)</font> |
| <font style="color:#404040;">线控底盘</font> | <font style="color:#404040;">决策控制单元</font> | <font style="color:#404040;">0x361</font> | <font style="color:#404040;">500ms</font> | <font style="color:#404040;">无</font> |
| <font style="color:#404040;">数据长度</font> | <font style="color:#404040;">0x08</font> | | | |
| <font style="color:#404040;">位置</font> | <font style="color:#404040;">功能</font> | <font style="color:#404040;">数据类型</font> | <font style="color:#404040;">说明</font> | |
| <font style="color:#404040;">byte [0]</font> | <font style="color:#404040;">电池SOC</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">范围 0~100</font> | |
| <font style="color:#404040;">byte [1]</font> | <font style="color:#404040;">电池SOH</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">范围 0~100</font> | |
| <font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[2]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[3]</font> | <font style="color:#404040;">电池电压值高八位</font><br/><font style="color:#404040;">电池电压值低八位</font> | <font style="color:#404040;">unsigned int16</font> | <font style="color:#404040;">单位：</font><font style="color:#404040;">0.01V </font> | |
| <font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[4]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[5]</font> | <font style="color:#404040;">电池电流值高八位</font><br/><font style="color:#404040;">电池电流值低八位</font> | <font style="color:#404040;">signed int16</font> | <font style="color:#404040;">单位：</font><font style="color:#404040;">0.1A</font> | |
| <font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[6]</font><br/><font style="color:#404040;">byte</font><font style="color:#404040;"> </font><font style="color:#404040;">[7]</font> | <font style="color:#404040;">电池温度高八位</font><br/><font style="color:#404040;">电池温度低八位</font> | <font style="color:#404040;">signed int16</font> | <font style="color:#404040;">单位：</font><font style="color:#404040;">0.1℃</font> | |


表格 3.13 电池 BMS 数据反馈

| <font style="color:#404040;">指令名称 </font> | <font style="color:#404040;">BMS数据反馈</font> | | | |
| :---: | :---: | --- | --- | --- |
| <font style="color:#404040;">发送节点</font> | <font style="color:#404040;">接 收 节 点 </font> | <font style="color:#404040;">ID </font> | <font style="color:#404040;">周期（ms）</font> | <font style="color:#404040;">接收超时(ms)</font> |
| <font style="color:#404040;">线控底盘</font> | <font style="color:#404040;">决策控制单元</font> | <font style="color:#404040;">0x362</font> | <font style="color:#404040;">500ms</font> | <font style="color:#404040;">无</font> |
| <font style="color:#404040;">数据长度</font> | <font style="color:#404040;">0x04</font> | | | |
| <font style="color:#404040;">位置</font> | <font style="color:#404040;">功能</font> | <font style="color:#404040;">数据类型</font> | <font style="color:#404040;">说明</font> | |
| <font style="color:#404040;">byte [0]</font> | <font style="color:#404040;">Alarm Status 1</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">BIT1</font><font style="color:#404040;">：过压</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT2</font><font style="color:#404040;">：欠压</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT3</font><font style="color:#404040;">：高温</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT4</font><font style="color:#404040;">：低温</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT7</font><font style="color:#404040;">：放电过流</font> | |
| <font style="color:#404040;">byte [1]</font> | <font style="color:#404040;">Alarm Status 2</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">BIT0</font><font style="color:#404040;">：充电过流</font> | |
| <font style="color:#404040;">byte [2]</font> | <font style="color:#404040;">Warning Status 1</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">BIT1</font><font style="color:#404040;">：过压</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT2</font><font style="color:#404040;">：欠压</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT3</font><font style="color:#404040;">：高温</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT4</font><font style="color:#404040;">：低温</font><font style="color:#404040;">  </font><font style="color:#404040;">BIT7</font><font style="color:#404040;">：放电过流</font> | |
| <font style="color:#404040;">byte [3]</font> | <font style="color:#404040;">Warning Status 2</font> | <font style="color:#404040;">unsigned int8</font> | <font style="color:#404040;">BIT0</font><font style="color:#404040;">：充电过流</font> | |


### 3.3.3 BUNKER MINI ROS Package 使用示
ROS提供一些标准操作系统服务，例如硬件抽象，底层设备控制，常用功能实现，进程间消息以及数据包管理。ROS是基于一种图状架构，从而不同节点的进程能接受，发布，聚合各种信息（例如传感，控制，状态，规划等等）。目前ROS主要支持UBUNTU。 

**开发准备**

硬件准备

+ CANlight can通讯模块 X1 
+ 笔记本电脑 X1 
+ AGILEX BUNKER 移动机器人底盘 X1 
+ AGILEX BUNKER配套遥控器FS-i6s X1 
+ AGILEX BUNKER顶部航空插座 X1

使用示例环境说明

+ 在Ubuntu 18.04 
+ ROS 环境
+ Git

**硬件连接与准备**

+ 将BUNKER顶部航空插头或者尾部插头CAN线引出，将CAN线中的CAN_H和CAN_L分别与CAN_TO_USB适配器相连； 
+ 打开BUNKER移动机器人底盘旋钮开关，检查来两侧的急停开关是否释放； 
+ 将CAN_TO_USB连接至笔记本的usb口。连接示意如图3.4所示。

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490311-03a313c5-888a-4f30-9d6b-dd207a6b923a.png" width="1188" title="" crop="0,0,1,1" id="u4c484a09" class="ne-image">

图3.4CAN线连接示意图

**ROS 安装和环境设置**

安装具体可以参考http://wiki.ros.org/kinetic/Installation/Ubuntu

**测试CANABLE硬件与CAN 通讯 **

设置CAN-TO-USB适配器

+ <font style="color:rgb(35, 31, 32);">使能 gs_usb 内核模块 </font>

```plain
sudo modprobe gs_usb
```

+ <font style="color:rgb(35, 31, 32);">设置500k波特率和使能can-to-usb适配器 </font>

```plain
sudo ip link set can0 up type can bitrate 500000
```

+ <font style="color:rgb(35, 31, 32);">如果在前面的步骤中没有发生错误，您应该可以使用命令立即查看can设备 </font>

```plain
ifconfig -a
```

+ <font style="color:rgb(35, 31, 32);">安装并使用can-utils来测试硬件 </font>

```plain
sudo apt install can-utils
```

+ <font style="color:rgb(35, 31, 32);">若此次can-to-usb已经和BUNKER机器人相连，且小车已经开启的情况下，使用下列指令可以监听来自BUNKER底盘的数据了 </font>

```plain
candump can0
```

+ 参考来源： 

[1]https://github.com/agilexrobotics/agx_sdk 

[2]https://wiki.rdu.im/_pages/Notes/Embedded-System/Linux/can-bus-in-linux.html

**AGILEX BUNKER ROS PACKAGE 下载与编译**

<font style="color:rgb(35, 31, 32);">下载ros 依赖包</font>

```plain
$ sudo apt install -y ros-$ROS_DISTRO-teleop-twist-keyboard
```

克隆编译bunker_ros源码

```plain
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
git clone  https://github.com/agilexrobotics/ugv_sdk.git
git clone https://github.com/agilexrobotics/bunker_ros.git
cd ..
catkin_make
source devel/setup.bash
```

<font style="color:rgb(35, 31, 32);">参考来源：https://github.com/agilexrobotics/bunker_ros</font>

**启动ROS 节点**

+ <font style="color:rgb(35, 31, 32);">启动基础节点 </font>

```plain
roslaunch bunker_bringup bunker_robot_base.launch
```

+ <font style="color:rgb(35, 31, 32);">启动键盘远程操作节点</font>

```plain
roslaunch bunker_bringup bunker_teleop_keyboard.launch
```

Github ROS开发包目录与使用说明

*_base:：底盘收发层次can消息的核心节点，基于ros的通信机制，可通过topic控制 底盘运动和读取 bunker mini 的状态。

*_msgs：定义 底盘状态反馈topic的具体消息格式

*_bringup：底盘节点和键盘控制节点的启动文件，以及使能usb_to_can模块的脚本

# **<font style="color:rgb(35, 31, 32);">4. 固件升级</font>**
为了方便用户对底盘所使用的固件版本进行升级，BUNKER MINI底盘提供了固件升级的硬件接口以及与之对应的客户端软件。其客户端界面如下图所示。

**升级准备**

+ 松灵USB TO CAN模块 X 1 
+ micro USB线X 1
+ BUNKER MINI底盘 X 1
+ 电脑(WINDOWS 操作系统) X 1

**升级过程**

1、<font style="color:rgb(0, 0, 0);">电脑插上USBTOCAN模块，再打开AgxTEST 软件(顺序不能错，先打开软件再插上模块会识别不到设备)</font>

<font style="color:rgb(0, 0, 0);">2、点击Open Serial按键，然后按下车体电源按键，连接成功的话会识别到主控的版本信息，如图所示</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490258-68dd6bbd-500c-4af8-aaef-505ba44e93f9.png" width="553" title="" crop="0,0,1,1" id="uacea6d02" class="ne-image">

<font style="color:rgb(0, 0, 0);">3、点击Load Firmware File按钮加载要升级的固件，加载成功会获取到固件信息，如图所示</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490277-15c9fdca-260a-4070-ad78-5085fb60400a.png" width="554" title="" crop="0,0,1,1" id="u71473767" class="ne-image">

<font style="color:rgb(0, 0, 0);">4、在节点列表框中点击要升级的节点，然后点击Start Upgrade Firmware就可以开始升级固件，升级成功后会弹框提示。</font>

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490297-a87833fe-0336-4129-a052-7102736fceb5.png" width="554" title="" crop="0,0,1,1" id="u5e4f16a4" class="ne-image">

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490362-fa77582c-55af-439b-8374-613eccaae4fb.png" width="553" title="" crop="0,0,1,1" id="ud8926ddf" class="ne-image">

# **5. 产品尺寸 Product Dimensions**
## **5.1产品外形尺寸说明图**
<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490713-47354296-a54e-44c5-9b97-92efae5a75ee.png" width="911" title="" crop="0,0,1,1" id="uc908cc83" class="ne-image">

## **5.2顶部扩张支架尺寸说明图**
<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490793-1d1d939a-0579-4c71-8387-41cabcfdfa77.png" width="712" title="" crop="0,0,1,1" id="ua568a9dc" class="ne-image">

<img src="https://cdn.nlark.com/yuque/0/2025/png/33709251/1746598490891-a045152e-c4ff-47cc-9b88-4aca7cd278d4.png" width="992" title="" crop="0,0,1,1" id="u2497022a" class="ne-image">
