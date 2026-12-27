// 今日节奏 · 组件入口（骨架）
// 三条时间线共用一条 entries 时间线：日程(event) / 打卡(checkin) / 随手记(journal)
// 业务逻辑放同目录 service.py，界面只做展示与输入。

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root

    property var context: null
    property string selectedKind: "event"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 14

        // 头部：标题 + 日期 + 「+ 记一笔」
        RowLayout {
            Layout.fillWidth: true
            Text { text: qsTr("今日节奏"); font.pixelSize: 18; font.weight: Font.DemiBold }
            Item { Layout.fillWidth: true }
            Button { text: qsTr("+ 记一笔"); onClicked: root.openComposer() }
        }

        // 时间线占位
        ListView {
            id: timeline
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 10
            model: []          // TODO: 由 service.list_today() 注入
            delegate: Item { height: 56; width: timeline.width }
        }

        // 底部快速输入（Ctrl+N 聚焦）
        TextField {
            id: quickInput
            Layout.fillWidth: true
            placeholderText: qsTr("快速记录，回车保存…")
            onAccepted: root.saveQuick(text)
        }
    }

    // ---- 待实现（v3 第 07 页）----
    function openComposer() { /* TODO: 分段控件选类型 → 时间/标题/标签 → Ctrl+Enter 保存 */ }
    function saveQuick(text) { /* TODO: journal_service.create_quick(text) → 刷新时间线 */ }
    function refresh() { /* TODO: 订阅 EventBus.entries.changed 后重新拉当日数据 */ }
    function unload() { /* TODO: 退订事件、停提醒 */ }
}
