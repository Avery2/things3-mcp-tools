-- Test with notes and escaping
on escapeForJSON(sourceText)
    -- Escape backslashes first
    set AppleScript's text item delimiters to "\\"
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\\"
    set sourceText to textItems as text

    -- Escape quotes
    set AppleScript's text item delimiters to "\""
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\""
    set sourceText to textItems as text

    -- Escape newlines (return)
    set AppleScript's text item delimiters to return
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    -- Escape newlines (linefeed)
    set AppleScript's text item delimiters to linefeed
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    -- Reset delimiters
    set AppleScript's text item delimiters to ""
    return sourceText
end escapeForJSON

tell application "Things3"
    set taskList to to dos of list "Inbox"
    set output to "["
    set itemCount to 0

    repeat with aTodo in taskList
        if itemCount > 0 then
            set output to output & ","
        end if

        set taskId to id of aTodo
        set taskTitle to my escapeForJSON(name of aTodo)
        set taskNotes to my escapeForJSON(notes of aTodo)

        set output to output & "{"
        set output to output & "\"uuid\":\"" & taskId & "\","
        set output to output & "\"title\":\"" & taskTitle & "\","
        set output to output & "\"notes\":\"" & taskNotes & "\""
        set output to output & "}"

        set itemCount to itemCount + 1

        if itemCount >= 5 then
            exit repeat
        end if
    end repeat

    set output to output & "]"
    return output
end tell
