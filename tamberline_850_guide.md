# Tamberline Home Goods – EDI 850 Purchase Order Implementation Guide

*Fictional document written for training purposes. Tamberline Home Goods, its identifiers and its rules are invented.*

Version 3.2 · X12 version 004010 · Transaction set 850

## 1. Introduction

This guide describes how Tamberline Home Goods ("Tamberline") sends purchase orders to its suppliers using the X12 850 transaction set. Suppliers must follow this guide in addition to the X12 004010 standard. Where this guide and the standard differ, this guide takes priority for orders sent by Tamberline.

Tamberline sends purchase orders for its distribution centres and, for drop-ship items, directly for delivery to customers. All orders are sent as EDI; Tamberline does not send paper or email purchase orders to EDI-enabled suppliers.

## 2. Supplier onboarding and testing

New suppliers must complete testing before Tamberline sends live orders. Testing consists of:

1. Exchanging test 850 orders and returning a 997 functional acknowledgment for each.
2. Returning an 855 purchase order acknowledgment for at least five test orders, including one with a rejected line.
3. Sending an 856 advance ship notice for at least three test orders.

Testing normally takes two to four weeks. A supplier is moved to production only after the Tamberline EDI team confirms in writing that all test documents passed validation.

## 3. Communication and envelopes

Tamberline exchanges documents over AS2. Each transmission contains one interchange (ISA/IEA) and may contain several functional groups and transaction sets.

| Element | Value |
| --- | --- |
| ISA05 / ISA06 (sender) | ZZ / TAMBERLINE |
| ISA07 / ISA08 (receiver) | ZZ / the supplier's assigned ID |
| ISA11 | U |
| ISA12 | 00401 |
| ISA15 | P in production, T in testing |
| GS01 | PO |
| GS02 | TAMBERLINE |
| GS08 | 004010 |

Delimiters: element separator `*`, sub-element separator `>`, segment terminator `~`. Suppliers must accept documents with or without a line break after each segment terminator.

Interchange control numbers (ISA13) increase by one for each interchange. Suppliers should reject a duplicate ISA13 received within 30 days.

## 4. Acknowledgment requirements

- **997 functional acknowledgment:** required for every functional group, within 4 hours of receipt.
- **855 purchase order acknowledgment:** required for every purchase order, within 24 hours of receipt. The 855 must confirm, change or reject each line individually.
- **856 advance ship notice:** required for every shipment, sent no later than the time the shipment leaves the supplier's facility.

Late or missing acknowledgments are subject to the compliance charges in section 12.

## 5. Purchase order types

The purpose of each order is given in BEG01 and its type in BEG02.

| BEG01 | Meaning | Supplier action |
| --- | --- | --- |
| 00 | Original | Process as a new order |
| 05 | Replace | Replace the earlier order with the same PO number completely; lines not repeated are cancelled |
| 01 | Cancellation | Cancel the whole order if it has not shipped |

| BEG02 | Meaning |
| --- | --- |
| SA | Stand-alone order for a distribution centre |
| DS | Drop-ship order, delivered directly to the end customer |

Tamberline does not use the 860 purchase order change transaction. All changes are sent as a complete replacement order (BEG01 = 05) with the same PO number. If a replacement arrives after the original order has shipped, the supplier must contact the Tamberline buyer instead of processing it.

## 6. Transaction set structure

| Segment | Name | Usage | Max use |
| --- | --- | --- | --- |
| ST | Transaction set header | Mandatory | 1 |
| BEG | Beginning segment for purchase order | Mandatory | 1 |
| REF | Reference identification | Optional | 5 |
| DTM | Date/time reference | Mandatory | 5 |
| N1 | Name | Mandatory | 3 |
| N3 | Address information | Conditional | 2 per N1 |
| N4 | Geographic location | Conditional | 1 per N1 |
| PO1 | Baseline item data | Mandatory | 1,000 |
| PID | Product description | Optional | 1 per PO1 |
| CTT | Transaction totals | Mandatory | 1 |
| SE | Transaction set trailer | Mandatory | 1 |

A single 850 may contain at most 1,000 PO1 lines. Larger orders are split into several purchase orders with different PO numbers.

## 7. Header segments

### 7.1 BEG – Beginning segment

`BEG*00*SA*4500123456**20261023~`

- BEG01: purpose code (see section 5).
- BEG02: order type, SA or DS.
- BEG03: PO number, up to 10 digits. PO numbers are unique within Tamberline and are never reused.
- BEG05: order date, CCYYMMDD.

### 7.2 REF – Reference identification

`REF*DP*042~`

| REF01 | Meaning |
| --- | --- |
| DP | Department number (3 digits) |
| IA | Supplier number assigned by Tamberline |
| CO | Customer order number, sent only on drop-ship orders |

The department number must be printed on the packing list and the carton labels.

### 7.3 DTM – Dates

| DTM01 | Meaning |
| --- | --- |
| 002 | Requested delivery date |
| 037 | Ship no earlier than |
| 038 | Ship no later than |

Every order includes 037 and 038, which together form the ship window. Shipping before the window or after it is a compliance violation (section 12). Requested delivery date (002) is sent only on drop-ship orders.

## 8. Party segments

### 8.1 N1 – Name

`N1*ST*TAMBERLINE DC 12*92*0012~`

| N1 qualifier | Party |
| --- | --- |
| ST | Ship-to location |
| BT | Bill-to party |
| VN | Vendor (the supplier) |

N1 code qualifier 92 means the location code is assigned by Tamberline. Distribution centre codes are four digits, for example 0012. For drop-ship orders, the ST party is the end customer and N104 is not sent.

### 8.2 N3 and N4 – Address

N3 carries up to two address lines. N4 carries city, state, postal code and country.

Every ST party is followed by N3 and N4. The BT party is always Tamberline's accounts payable office and is sent without N3 and N4; suppliers must use the bill-to address on file.

## 9. Line items

### 9.1 PO1 – Baseline item data

`PO1*1*24*EA*12.50**VP*WC-1001*BP*0001234567~`

- PO101: line number, starting at 1 and increasing by 1.
- PO102: quantity ordered, a whole number.
- PO103: unit of measure (section 9.3).
- PO104: unit price in US dollars, with up to two decimal places.
- PO106/PO107: VP, supplier's item number. Always sent.
- PO108/PO109: BP, Tamberline's item number (10 digits). Always sent.
- PO110/PO111: UP, UPC code. Sent when the item has one.

The position of each qualifier pair may vary; suppliers must identify item numbers by their qualifier, not by element position.

Unit prices are fixed by the supplier's price agreement. If PO104 differs from the agreed price, the supplier must not adjust the order; instead, it must report the difference on the 855 and contact the buyer.

### 9.2 PID – Product description

`PID*F****BLUE WIDGET 10MM~`

PID05 carries a free-form description of up to 80 characters. The description is informational; the item numbers in PO1 are what identify the item.

### 9.3 Units of measure

| Code | Meaning |
| --- | --- |
| EA | Each |
| CA | Case |
| PK | Pack |
| DZ | Dozen |

Tamberline orders each item in one unit of measure only, as agreed when the item was set up. An order line in a different unit of measure from the item setup must be rejected on the 855.

## 10. Summary segments

### 10.1 CTT – Transaction totals

`CTT*3~`

CTT01 is the number of PO1 segments in the transaction set. If CTT01 does not match the number of PO1 segments received, the supplier must reject the whole order with a 997 and must not process any lines.

### 10.2 SE – Transaction set trailer

SE01 is the number of segments from ST to SE inclusive. SE02 must match ST02.

## 11. Drop-ship orders

Drop-ship orders (BEG02 = DS) are delivered directly to Tamberline's customers. For these orders:

- The ST party is the customer's delivery address.
- REF*CO carries the customer order number, which must appear on the packing slip.
- DTM*002 gives the delivery date promised to the customer. Suppliers must choose a carrier service that meets this date.
- Packing slips must not show prices.

Drop-ship orders contain at most 20 lines.

## 12. Compliance charges

Tamberline charges suppliers for errors that disrupt its operations. Charges are deducted from the supplier's next payment.

| Violation | Charge |
| --- | --- |
| 997 not received within 4 hours | USD 50 per functional group |
| 855 not received within 24 hours | USD 100 per order |
| 856 missing or sent after the shipment arrived | USD 250 per shipment |
| Shipment outside the ship window (037–038) | 3% of the order value |
| Wrong unit of measure shipped | USD 150 per line |

A supplier may dispute a charge within 30 days of the deduction by contacting the Tamberline EDI team with the PO number and supporting documents.

## 13. Contacts

All EDI questions, testing requests and disputes about compliance charges go to the Tamberline EDI team through the supplier portal. Questions about prices, quantities or delivery dates go to the buyer named on the supplier's account.
