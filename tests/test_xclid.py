from twscrape.xclid import get_scripts_list


def test_get_scripts_list_parses_legacy_manifest():
    text = 'window.__legacy=e=>e+"."+{"ondemand.s":"0dbf75d","bundle.Login":"a4346d0"}[e]+"a.js"'

    scripts = list(get_scripts_list(text))

    assert scripts == [
        "https://abs.twimg.com/responsive-web/client-web/ondemand.s.0dbf75da.js",
        "https://abs.twimg.com/responsive-web/client-web/bundle.Login.a4346d0a.js",
    ]


def test_get_scripts_list_parses_current_manifest():
    text = (
        'g.u=e=>(({20113:"ondemand.s",29412:"bundle.Login"}[e]||e)+"."+'
        '{20113:"0dbf75d",29412:"a4346d0"}[e]+"a.js"),g.g=function(){}'
    )

    scripts = list(get_scripts_list(text))

    assert scripts == [
        "https://abs.twimg.com/responsive-web/client-web/ondemand.s.0dbf75da.js",
        "https://abs.twimg.com/responsive-web/client-web/bundle.Login.a4346d0a.js",
    ]
