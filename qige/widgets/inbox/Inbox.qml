// 临时中转 · 组件入口（骨架）
// 接收从桌面 / 资源管理器拖入的文件，先标记「待整理」，再批量归入收纳盒。
// 拖入只登记，不移动——移动一律走 organizer_service。

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root

    property var context: null
    property int pendingCount: 0

    DropArea {
        anchors.fill: parent
        onDropped: function (drop) { /* TODO: inbox_service.mark_pending(drop.urls) */ }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 10

        Text { text: qsTr("临时中转"); font.pixelSize: 18; font.weight: Font.DemiBold }
        Text {
            text: qsTr("拖到这里，自动归类")
            opacity: 0.6
            font.pixelSize: 13
        }
        Item { Layout.fillHeight: true }
        Text {
            text: root.pendingCount > 0 ? qsTr("待整理 " + root.pendingCount + " 项")
                                        : qsTr("暂无待整理")
            opacity: 0.7
        }
    }

    // 待实现：待整理清单、一键归入、撤销入口、超期提醒
    function refresh() { /* TODO */ }
    function unload() { /* TODO */ }
}
