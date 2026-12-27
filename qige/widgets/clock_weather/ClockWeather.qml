// 时钟天气 · 组件入口（骨架）
// 只搭结构与尺寸响应，数据绑定与刷新逻辑留空。
// 数据来源：Context.clock（本地时间）、Context.services.weather（manifest 声明 network 才有）

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root

    // 由 WidgetHost 注入：Context.bridge / Context.storage / Context.services
    property var context: null

    // ---- 结构占位 ----
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 12

        Text {
            id: dateText
            text: qsTr("12月23日 · 周三")
            font.pixelSize: 15
            opacity: 0.72
        }

        Text {
            id: clockText
            text: qsTr("09:41")
            font.pixelSize: 84
            font.weight: Font.DemiBold
            Layout.fillWidth: true
        }

        RowLayout {
            spacing: 8
            Text { text: qsTr("上海 · 晴"); opacity: 0.8 }
            Item { Layout.fillWidth: true }
            Text { text: qsTr("更新 09:40"); opacity: 0.45; font.pixelSize: 12 }
        }

        Item { Layout.fillHeight: true }
    }

    // ---- 待实现（v3 第 02 页 / 第 06 页）----
    // TODO: 每秒 tick 只在 show_seconds=true 时启动，避免无谓重绘
    // TODO: 天气失败时保留上次结果并标注“更新于 …”，不要留空白
    // TODO: 组件卸载时停掉 Timer（WidgetHost.dispose 会调 unload()）
    function unload() {
        // TODO
    }
}
