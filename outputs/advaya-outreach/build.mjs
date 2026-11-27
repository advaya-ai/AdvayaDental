import fs from "node:fs/promises";
import { createRequire } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";

const resolveBundled = createRequire(process.argv[2] + "\\package.json");
const { Workbook, SpreadsheetFile } = await import(pathToFileURL(resolveBundled.resolve("@oai/artifact-tool")));

const leads = [
  ["M01","Mumbai","Chembur","Srinidhi Dental & Implant Clinic","+91 93216 36840","First pass","Split consultation hours. Ask who handles enquiries between sessions.","https://srinidhidental.com/"],
  ["M02","Mumbai","Chembur","Dr. Akshay’s DentAvenue","+91 79000 74487","First pass","Implant and full-mouth consultations. Ask how the team follows up on missed enquiries.","https://www.dentavenue.in/"],
  ["M03","Mumbai","Chembur","RESODENT","+91 93213 07140","First pass","Offers WhatsApp appointment requests. Ask what happens when a patient calls instead.","https://resodent.in/"],
  ["M04","Mumbai","Andheri West","JMG Advanced Dental","+91 84337 42300","Second pass","Dental centre inside a multispecialty clinic. Confirm who controls dental call routing.","https://jmgdentalclinic.com/"],
  ["M05","Mumbai","Chembur","Urban Smiles Dental Care","+91 77439 77555","Second pass","Promotes WhatsApp booking during clinic hours. Ask about missed phone enquiries after closing.","https://urbansmilesdentalcare.in/"],
  ["M06","Mumbai","Bandra West","Divine Smiles Dental Care","+91 96197 17165","Second pass","Two Mumbai branches. Ask whether Bandra handles scheduling locally.","https://divinesmiles.in/"],
  ["M07","Mumbai","Bandra West","Dazzle Dental Clinic","+91 22 4149 8949","Second pass","Two branches with online booking. Ask how phone enquiries are handled across branches.","https://www.dazzle.dental/contact"],
  ["B01","Bengaluru","Koramangala","Tooth District","+91 96064 71296","First pass","Public phone and WhatsApp. Ask how enquiries are handled on Wednesdays, when the clinic is closed.","https://www.toothdistrict.in/"],
  ["B02","Bengaluru","Indiranagar","Excellence Dental","+91 96860 39281","First pass","Appointment-only consultations. Ask how the team follows up after closing.","https://theexcellencedental.com/"],
  ["B03","Bengaluru","Indiranagar","Dr. C Jagadeesh’s Dental Clinic","+91 81970 93444","First pass","Multispecialty clinic. Ask how calls are covered while staff are with patients.","https://www.drcjagadeesh.com/"],
  ["B04","Bengaluru","Jayanagar","Smile & Glow Dental Clinic","+91 77608 39626","Second pass","Two Bengaluru branches. Ask whether Jayanagar controls its booking calendar.","https://www.smilenglow.in/"],
  ["B05","Bengaluru","Whitefield","Growing Smiles Dentists","+91 93193 73963","Second pass","Advertises 24/7 phone availability. Ask whether any overflow remains.","https://www.growingsmilesdentists.com/contact-us"],
  ["B06","Bengaluru","Indiranagar","Apollo Dental Indiranagar (CMH Road)","+91 90710 55544","Second pass","Chain-branded location. Confirm whether the branch can approve a pilot.","https://www.apollodentalindiranagar.com/contact.php"],
];

const workbook = Workbook.create();
const prospects = workbook.worksheets.add("Prospects");
const calls = workbook.worksheets.add("Call log");
const folder = new URL("./", import.meta.url);
const file = (name) => new URL(name, folder);
const end = 204;

function setUp(sheet, title, subtitle, headers, widths, tableName, lastRow) {
  sheet.showGridLines = false;
  const area = sheet.getRangeByIndexes(0, 0, lastRow, headers.length);
  area.format.font = { name: "Arial", size: 10, color: "#182C40" };
  area.format.verticalAlignment = "center";
  widths.forEach((width, i) => {
    sheet.getRangeByIndexes(0, i, lastRow, 1).format.columnWidthPx = width;
  });
  sheet.getRange("A2").values = [[title]];
  sheet.getRange("A2").format.font = { name: "Arial", size: 16, bold: true, color: "#163353" };
  sheet.getRange("A2").format.rowHeight = 27;
  sheet.getRange("A3").values = [[subtitle]];
  sheet.getRange("A3").format.font = { name: "Arial", size: 10, italic: true, color: "#465D73" };
  sheet.getRangeByIndexes(3, 0, 1, headers.length).values = [headers];
  const table = sheet.tables.add(sheet.getRangeByIndexes(3, 0, lastRow - 3, headers.length), true, tableName);
  table.style = "TableStyleMedium2";
  const header = sheet.getRangeByIndexes(3, 0, 1, headers.length);
  header.format.font = { name: "Arial", size: 10, bold: true, color: "#FFFFFF" };
  header.format.rowHeight = 25;
  sheet.freezePanes.freezeRows(4);
}

setUp(prospects, "Dental outreach prospects",
  "Clinic websites checked 26 Nov 2026. Filter for Callback due, then sort by Next callback (IST).",
  ["Lead ID","City","Area","Clinic","Public clinic phone","Status","Next callback (IST)","Call order","Decision maker","Missed enquiries / 30d","Open consult slots?","Meeting (IST)","Next action / notes","Website observation / question","Clinic website"],
  [92,106,125,247,155,145,159,116,164,181,154,157,330,420,355], "DentalProspects", end);

prospects.getRange("E5:E204").setNumberFormat("@");
prospects.getRange("G5:G204").setNumberFormat("dd mmm yyyy hh:mm");
prospects.getRange("L5:L204").setNumberFormat("dd mmm yyyy hh:mm");
prospects.getRange("F5:M204").format.fill = "#FFF8E9";
prospects.getRange("A5:O17").values = leads.map(([id, city, area, clinic, phone, order, observation, source]) =>
  [id, city, area, clinic, phone, "New", null, order, null, null, null, null, null, observation, source]);
prospects.getRange("N5:N17").format.wrapText = true;
prospects.getRange("A5:O17").format.rowHeight = 34;
prospects.getRange("F5:F204").dataValidation = {rule:{type:"list", values:["New","Attempted","Callback due","Meeting booked","Nurture","Not a fit","Do not contact"]}};
prospects.getRange("K5:K204").dataValidation = {rule:{type:"list", values:["Yes","No","Unknown"]}};

setUp(calls, "Call log",
  "Add one row per attempt. Copy the Lead ID from Prospects and update the next callback there.",
  ["Call time (IST)","Lead ID","Outcome","Spoke with","Objection / notes","Next step"],
  [166,100,180,190,340,300], "DentalCallLog", end);
calls.getRange("A5:A204").setNumberFormat("dd mmm yyyy hh:mm");
calls.getRange("C5:C204").dataValidation = {rule:{type:"list", values:["No answer","Voicemail","Front desk reached","Decision maker reached","Callback requested","Meeting booked","Declined","Wrong number","Do not contact"]}};

workbook.recalculate();
const rows = prospects.getRange("A5:O17").values;
if (rows.length !== 13 || new Set(rows.map(row => row[4])).size !== 13 ||
    rows.filter(row => row[1] === "Mumbai").length !== 7 ||
    rows.filter(row => row[1] === "Bengaluru").length !== 6 ||
    rows.some(row => !row[4].startsWith("+91 ") || row[5] !== "New" || !row[14].startsWith("https://"))) {
  throw new Error("Prospect verification failed.");
}
for (const [sheetName, range, name] of [
  ["Prospects","A1:H12","prospects-preview.png"],
  ["Prospects","I4:O12","qualification-preview.png"],
  ["Call log","A1:F9","calls-preview.png"],
]) {
  const preview = await workbook.render({ sheetName, range, scale: 1, format: "png" });
  await fs.writeFile(file(name), new Uint8Array(await preview.arrayBuffer()));
}
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(fileURLToPath(file("Advaya Dental Outreach.xlsx")));
