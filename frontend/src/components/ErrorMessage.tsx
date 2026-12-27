interface ErrorMessageProps {
    message: string
}

function ErrorMessage({ message }: ErrorMessageProps) {
    if (!message) return null

    return (
        <div className="ml-11 text-sm text-red-600 bg-red-50 border border-red-100 rounded-lg px-4 py-3">
            {message}
        </div>
    )
}

export default ErrorMessage