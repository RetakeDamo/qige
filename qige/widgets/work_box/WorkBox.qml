// 工作收纳盒 · 组件入口（骨架）
// 项目卡 + 最近文件列表。列表点击只做「打开」，移动/重命名一律交给 organizer_service。

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root

    property var context: null
    property int boxId: 1

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Text { text: qsTr("工作"); font.pixelSize: 18; font.weight: Font.DemiBold }
            Item { Layout.fillWidth: true }
            Text { text: qsTr("⋯"); opacity: 0.6 }
        }

        // 项目卡占位
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 180
            radius: 16
            color: "#1f4a3d"

            Column {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 8
                Text { text: qsTr("Q1 产品规划"); color: "white"; font.pixelSize: 16 }
                Text { text: qsTr("68%"); color: "white"; font.pixelSize: 40 }
            }
        }

        // 最近文件占位
        ListView {
            id: recent
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: []          // TODO: 由 box_id 对应的 items 查询注入
            delegate: Item { height: 44; width: recent.width }
        }
    }

    function refresh() { /* TODO */ }
    function unload() { /* TODO */ }
}
