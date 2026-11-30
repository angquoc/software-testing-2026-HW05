/*
   Licensed to the Apache Software Foundation (ASF) under one or more
   contributor license agreements.  See the NOTICE file distributed with
   this work for additional information regarding copyright ownership.
   The ASF licenses this file to You under the Apache License, Version 2.0
   (the "License"); you may not use this file except in compliance with
   the License.  You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
*/
var showControllersOnly = false;
var seriesFilter = "";
var filtersOnlySampleSeries = true;

/*
 * Add header in statistics table to group metrics by category
 * format
 *
 */
function summaryTableHeader(header) {
    var newRow = header.insertRow(-1);
    newRow.className = "tablesorter-no-sort";
    var cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Requests";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 3;
    cell.innerHTML = "Executions";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 7;
    cell.innerHTML = "Response Times (ms)";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Throughput";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 2;
    cell.innerHTML = "Network (KB/sec)";
    newRow.appendChild(cell);
}

/*
 * Populates the table identified by id parameter with the specified data and
 * format
 *
 */
function createTable(table, info, formatter, defaultSorts, seriesIndex, headerCreator) {
    var tableRef = table[0];

    // Create header and populate it with data.titles array
    var header = tableRef.createTHead();

    // Call callback is available
    if(headerCreator) {
        headerCreator(header);
    }

    var newRow = header.insertRow(-1);
    for (var index = 0; index < info.titles.length; index++) {
        var cell = document.createElement('th');
        cell.innerHTML = info.titles[index];
        newRow.appendChild(cell);
    }

    var tBody;

    // Create overall body if defined
    if(info.overall){
        tBody = document.createElement('tbody');
        tBody.className = "tablesorter-no-sort";
        tableRef.appendChild(tBody);
        var newRow = tBody.insertRow(-1);
        var data = info.overall.data;
        for(var index=0;index < data.length; index++){
            var cell = newRow.insertCell(-1);
            cell.innerHTML = formatter ? formatter(index, data[index]): data[index];
        }
    }

    // Create regular body
    tBody = document.createElement('tbody');
    tableRef.appendChild(tBody);

    var regexp;
    if(seriesFilter) {
        regexp = new RegExp(seriesFilter, 'i');
    }
    // Populate body with data.items array
    for(var index=0; index < info.items.length; index++){
        var item = info.items[index];
        if((!regexp || filtersOnlySampleSeries && !info.supportsControllersDiscrimination || regexp.test(item.data[seriesIndex]))
                &&
                (!showControllersOnly || !info.supportsControllersDiscrimination || item.isController)){
            if(item.data.length > 0) {
                var newRow = tBody.insertRow(-1);
                for(var col=0; col < item.data.length; col++){
                    var cell = newRow.insertCell(-1);
                    cell.innerHTML = formatter ? formatter(col, item.data[col]) : item.data[col];
                }
            }
        }
    }

    // Add support of columns sort
    table.tablesorter({sortList : defaultSorts});
}

$(document).ready(function() {

    // Customize table sorter default options
    $.extend( $.tablesorter.defaults, {
        theme: 'blue',
        cssInfoBlock: "tablesorter-no-sort",
        widthFixed: true,
        widgets: ['zebra']
    });

    var data = {"OkPercent": 99.93503860133978, "KoPercent": 0.06496139866021809};
    var dataset = [
        {
            "label" : "FAIL",
            "data" : data.KoPercent,
            "color" : "#FF6347"
        },
        {
            "label" : "PASS",
            "data" : data.OkPercent,
            "color" : "#9ACD32"
        }];
    $.plot($("#flot-requests-summary"), dataset, {
        series : {
            pie : {
                show : true,
                radius : 1,
                label : {
                    show : true,
                    radius : 3 / 4,
                    formatter : function(label, series) {
                        return '<div style="font-size:8pt;text-align:center;padding:2px;color:white;">'
                            + label
                            + '<br/>'
                            + Math.round10(series.percent, -2)
                            + '%</div>';
                    },
                    background : {
                        opacity : 0.5,
                        color : '#000'
                    }
                }
            }
        },
        legend : {
            show : true
        }
    });

    // Creates APDEX table
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.7915955816925249, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.8171018548843303, 500, 1500, "GET /api/users/me"], "isController": false}, {"data": [0.804703174790511, 500, 1500, "POST /api/login"], "isController": false}, {"data": [0.7943929521886758, 500, 1500, "POST /api/checkout"], "isController": false}, {"data": [0.9484794983409942, 500, 1500, "POST /api/cart"], "isController": false}, {"data": [0.7689800057954216, 500, 1500, "POST /api/register"], "isController": false}, {"data": [0.7678026684744091, 500, 1500, "GET /api/orders/:id"], "isController": false}, {"data": [0.48754061178201435, 500, 1500, "TX W3 customer journey"], "isController": true}, {"data": [0.8658711253166084, 500, 1500, "GET /api/products/:id"], "isController": false}]}, function(index, item){
        switch(index){
            case 0:
                item = item.toFixed(3);
                break;
            case 1:
            case 2:
                item = formatDuration(item);
                break;
        }
        return item;
    }, [[0, 0]], 3);

    // Create statistics table
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 266312, 173, 0.06496139866021809, 405.7039938117699, 0, 4542, 81.0, 3387.0, 3644.9500000000007, 4042.9900000000016, 362.0233788866821, 152.67872155379604, 97.47503220280892], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["GET /api/users/me", 33587, 0, 0.0, 410.58668532467885, 0, 4316, 262.0, 1966.9000000000015, 2440.0, 3364.0, 45.82078231069784, 21.209473658114916, 13.037968953783587], "isController": false}, {"data": ["POST /api/login", 33892, 0, 0.0, 461.14041661748934, 0, 4291, 358.0, 2161.0, 2739.9500000000007, 3641.950000000008, 46.233848437227174, 29.906082219929306, 10.790907984860638], "isController": false}, {"data": ["POST /api/checkout", 32691, 76, 0.23247988743079134, 488.0527668165557, 1, 4289, 338.0, 2222.0, 2817.9500000000007, 3703.980000000003, 45.32843041418297, 14.211370727971183, 19.815875079121273], "isController": false}, {"data": ["POST /api/cart", 32851, 36, 0.10958570515357219, 130.52762472984017, 0, 2305, 43.0, 675.9000000000015, 885.9500000000007, 1391.9900000000016, 45.31053668938331, 13.122449743558445, 18.036030564371416], "isController": false}, {"data": ["POST /api/register", 34510, 0, 0.0, 553.6416980585337, 1, 4291, 497.0, 2640.0, 3284.0, 3544.0, 46.91274447031827, 14.645499665418741, 12.2925570177272], "isController": false}, {"data": ["GET /api/orders/:id", 32453, 0, 0.0, 567.223615690381, 0, 4542, 461.0, 2556.0, 3124.9500000000007, 3893.0, 45.09597119682954, 19.90405990583178, 12.991847607077398], "isController": false}, {"data": ["TX W3 customer journey", 32626, 173, 0.5302519463004965, 2958.4733648010765, 4, 13164, 4503.5, 8885.0, 9976.900000000001, 11457.970000000005, 45.32673146280335, 152.58110159206566, 97.68601917678758], "isController": true}, {"data": ["GET /api/products/:id", 66328, 61, 0.09196719334217826, 314.60796345434846, 0, 4245, 56.0, 2166.0, 2670.9500000000007, 3577.9900000000016, 90.74739912547133, 41.02221328428133, 11.598609676679555], "isController": false}]}, function(index, item){
        switch(index){
            // Errors pct
            case 3:
                item = item.toFixed(2) + '%';
                break;
            // Mean
            case 4:
            // Mean
            case 7:
            // Median
            case 8:
            // Percentile 1
            case 9:
            // Percentile 2
            case 10:
            // Percentile 3
            case 11:
            // Throughput
            case 12:
            // Kbytes/s
            case 13:
            // Sent Kbytes/s
                item = item.toFixed(2);
                break;
        }
        return item;
    }, [[0, 0]], 0, summaryTableHeader);

    // Create error table
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": [{"data": ["Non HTTP response code: java.net.SocketException/Non HTTP response message: Connection reset", 173, 100.0, 0.06496139866021809], "isController": false}]}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 266312, 173, "Non HTTP response code: java.net.SocketException/Non HTTP response message: Connection reset", 173, "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": ["POST /api/checkout", 32691, 76, "Non HTTP response code: java.net.SocketException/Non HTTP response message: Connection reset", 76, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["POST /api/cart", 32851, 36, "Non HTTP response code: java.net.SocketException/Non HTTP response message: Connection reset", 36, "", "", "", "", "", "", "", ""], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": ["GET /api/products/:id", 66328, 61, "Non HTTP response code: java.net.SocketException/Non HTTP response message: Connection reset", 61, "", "", "", "", "", "", "", ""], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
