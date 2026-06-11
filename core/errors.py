import traceback


async def error_handler(update, context):

    print("\n========== ERROR ==========\n")

    traceback.print_exception(
        context.error
    )

    print("\n===========================\n")