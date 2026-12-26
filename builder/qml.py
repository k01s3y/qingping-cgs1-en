"""Targeted QML edits for compatible CGS1 pages. All stock text comes from the device."""

from __future__ import annotations


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def replace_once(text: str, before: str, after: str) -> str:
    require(text.count(before) == 1, f"Replacement not unique: {before!r}")
    return text.replace(before, after, 1)


WEATHER_URL = "file:///data/custom/cgs1-weather/YandexWeatherPage.qml"
LOADER_QML = f'''import QtQuick 2.0

Item {{
    Loader {{
        id: weatherPage
        anchors.fill: parent
        asynchronous: true
        source: "{WEATHER_URL}"
    }}
    Text {{
        anchors.centerIn: parent
        visible: weatherPage.status === Loader.Error
        color: "white"
        font.pixelSize: 28
        text: "Weather unavailable"
    }}
    function restore() {{
        if (weatherPage.item && typeof weatherPage.item.restore === "function")
            weatherPage.item.restore();
    }}
}}
'''.encode("utf-8")


PAGE_URL = "file:///data/custom/cgs1-news/NewsPage.qml"
BANNER_URL = "file:///data/custom/cgs1-news/NewsBanner.qml"


def carousel(source: bytes) -> bytes:
    text = source.decode("utf-8")
    anchor = '''                        source: "qrc:/Main/Views/AirDatas/AirDatasView2.qml"
                    }'''
    text = replace_once(text, anchor, anchor + '''
                    ListElement {
                        name: "newsView"
                        source: "''' + PAGE_URL + '''"
                    }''')
    text = replace_once(text, "                        source: model.source",
                        '                        asynchronous: model.name === "newsView"\n                        source: model.source')
    text = replace_once(text, "                                loader.item.restore()",
                        '''                                if (loader.item && typeof loader.item.restore === "function")
                                    loader.item.restore()''')
    text = replace_once(text, "                        source: model.source",
                        '''                        source: model.source
                        onLoaded: if (model.name === "newsView" && newsBanner.item) newsBanner.item.deliverPending()''')
    text = replace_once(text, "                onCurrentIndexChanged: {",
                        '''                onCurrentItemChanged: if (newsBanner.item) newsBanner.item.deliverPending()
                onCurrentIndexChanged: {''')
    text = replace_once(text, "            // 页面指示器", '''            Loader {
                id: newsBanner
                x: 0; y: 82; width: parent.width; z: 20
                active: stackView.depth === 1
                source: "''' + BANNER_URL + '''"
                Connections {
                    target: newsBanner.item
                    onOpenNews: newsBanner.item.openInCarousel(id, channel, view, model)
                }
            }
            // 页面指示器''')
    require(text.count('name: "newsView"') == 1 and text.count(PAGE_URL) == 1,
            "News carousel entry is not unique")
    # The stock carousel waits for the vendor clock to be configured before
    # inserting the summary page. Our page obtains its own time and weather.
    insert = 'insertPage("airDatasView", "summaryView", "qrc:/Main/Views/Summary/SummaryView.qml");'
    require(text.count(insert) == 2, "Native weather hooks changed")
    initial = ("                        // 时间已初始化，则显示汇总界面\n"
               "                        if (datetimeManager.isInitialized) {\n"
               "                            " + insert + "\n"
               "                        }")
    # Keep the second native hook. insertPage ignores duplicate page names.
    text = replace_once(text, initial, "                        " + insert)
    return text.encode("utf-8")


def edits(resources: dict[str, bytes]) -> dict[str, bytes]:
    # Keep line breaks for JavaScript automatic semicolon insertion.
    main = carousel(resources["/Main/MainPage.qml"])
    main = b"".join(line.lstrip(b" \t") for line in main.splitlines(keepends=True))
    return {
        "/Main/MainPage.qml": main,
        "/Main/Views/Summary/SummaryView.qml": LOADER_QML,
    }
