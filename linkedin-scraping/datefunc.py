def convertor(id):
    from datetime import datetime
    import js2py

    # copyright: https://github.com/Ollie-Boyd/Linkedin-post-timestamp-extractor
    js_function = js2py.eval_js( """function extractUnixTimestamp(postId) {
    const asBinary = postId.toString(2);
    const first41Chars = asBinary.slice(0, 41);
    const timestamp = parseInt(first41Chars, 2);
    const dateObject = new Date(timestamp);
    const humanDateFormat = dateObject.toUTCString();
    return humanDateFormat;
    }""" )

    id_int = int(id)
    date_string = js_function(id_int)
    date = datetime.strptime(date_string, '%d %B %Y %H:%M:%S').date()

    return date