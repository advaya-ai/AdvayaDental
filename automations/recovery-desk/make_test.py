"""Builds TEMP test scenario: RD-01 logic with sending removed, seeded with 5 fake rows."""
import json
bp = json.load(open("blueprints/rd01-offer-sender.json", encoding="utf-8"))
def walk(flow):
    for m in flow:
        yield m
        for h in m.get("onerror") or []: yield from walk([h])
        for r in m.get("routes") or []: yield from walk(r["flow"])
f = bp["flow"]
for m in walk(f): m.pop("metadata", None)
f[1].pop("filter")
seed = {"id": 100, "module": "google-sheets:makeAPICall", "version": 2, "parameters": {"__IMTCONN__": 12860284},
 "mapper": {"url": "spreadsheets/1RzfxVL3z0NnuJXEai3hOOqAul1dRUmhTd0dMWs0LsVc/values/Offers!A1:append", "method": "POST",
  "qs": [{"key": "valueInputOption", "value": "RAW"}], "headers": [{"key": "Content-Type", "value": "application/json"}],
  "body": json.dumps({"values": [
   ["", "", "YES", "Test One", "9000000001", "recall", "2026-11-19 11:00", "30", "Dr Test", "1", "NO", "2000"],
   ["", "", "YES", "Test \"Two\"", "+91 90000 00002", "restorative", "2026-11-19 11:30", "30", "Dr Test", "1", "YES", "8000"],
   ["", "", "YES", "Test Three", "123", "other", "2026-11-19 12:00", "30", "Dr Test", "1", "YES", ""],
   ["", "", "YES", "Test Four", "9000000004", "cleaning", "19/11/2026 12:00", "30", "Dr Test", "1", "YES", ""],
   ["", "", "YES", "Test Five", "9000000005", "recall", "2026-11-16 10:00", "30", "Dr Test", "1", "YES", ""],
   ["", "", "YES", "Test Six", "09000000006", "cleaning", "2026-11-19 9:30", "30", "", "2", "YES", "1,500"],
   ["", "", "YES", "Test Seven", "9000000007", "recall", "2026-11-19 11:30", "30", "Dr Test", "3", "YES", ""]]})}}
router = [m for m in f if m["module"] == "builtin:BasicRouter"][0]
ok = {m["id"]: m for m in router["routes"][3]["flow"]}
ai = ok[21]; ai["filter"] = ok[20]["filter"]
fb = ok[24]; fb["onerror"] = [{"id": 2431, "module": "builtin:Ignore", "version": 1, "parameters": {}, "mapper": {}}]
note = {"id": 99, "module": "google-sheets:updateRow", "version": 2, "parameters": {"__IMTCONN__": 12860284},
 "mapper": {"mode": "map", "spreadsheetId": "1RzfxVL3z0NnuJXEai3hOOqAul1dRUmhTd0dMWs0LsVc", "sheetId": "Offers",
  "rowNumber": "{{2.`__ROW_NUMBER__`}}", "tableFirstRow": "A1:Z1", "valueInputOption": "RAW",
  "values": {"0": "{{40.offer_id}}", "1": "TEST_OK", "12": "{{23.line}}",
   "14": "{{formatDate(3.expires_at; \"YYYY-MM-DD HH:mm\"; 1.tz)}}",
   "20": "phone={{3.phone}} | key={{4.slot_key}} | text={{3.slot_text}} | busy={{if(24.result[1].start; \"yes\"; \"no\")}} | first={{3.first_name}} | ai_raw={{22.line_raw}} | unsafe={{220.unsafe}} | cv={{230.json}}"}}}
router["routes"][3]["flow"] = [ai, ok[22], ok[220], ok[23], ok[230], fb, note]
bp["name"] = "TEMP RD-01 logic test (delete me)"
bp["flow"] = [seed] + f
bp["metadata"]["scenario"]["dlq"] = False
bp["metadata"]["scenario"]["confidential"] = False
bp["metadata"].pop("designer", None)
json.dump(bp, open("test_rd01.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
