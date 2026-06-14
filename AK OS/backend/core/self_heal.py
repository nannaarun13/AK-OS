import traceback


def safe_execute(

    func,
    *args,
    **kwargs

):

    try:

        return func(

            *args,
            **kwargs

        )

    except Exception as e:

        traceback.print_exc()

        return {

            "error": str(e)
        }