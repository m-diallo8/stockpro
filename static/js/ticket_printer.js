/**
 * STOCKPRO - Impression de tickets de caisse
 * Format ticket thermique 80mm
 */

class TicketPrinter {
    constructor() {
        this.companyName = 'STOCKPRO';
        this.companyAddress = 'Bamako, Mali';
        this.companyPhone = '+223 00 00 00 00';
    }

    /**
     * Imprimer un ticket de vente
     */
    print(saleData) {
        const ticketWindow = window.open('', '_blank', 'width=300,height=600');
        
        ticketWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <title>Ticket ${saleData.sale_number}</title>
                <style>
                    @page { margin: 0; size: 80mm auto; }
                    body { 
                        font-family: 'Courier New', monospace;
                        font-size: 11px;
                        width: 80mm;
                        margin: 0;
                        padding: 5mm;
                    }
                    .center { text-align: center; }
                    .bold { font-weight: bold; }
                    .line { border-top: 1px dashed #000; margin: 5px 0; }
                    .item { display: flex; justify-content: space-between; }
                    .total { font-size: 14px; font-weight: bold; }
                    table { width: 100%; border-collapse: collapse; }
                    td { padding: 2px 0; }
                    .text-right { text-align: right; }
                </style>
            </head>
            <body>
                <div class="center">
                    <h3 style="margin:0">${this.companyName}</h3>
                    <p style="margin:2px 0;font-size:9px">${this.companyAddress}</p>
                    <p style="margin:2px 0;font-size:9px">Tel: ${this.companyPhone}</p>
                </div>
                
                <div class="line"></div>
                
                <p class="center" style="margin:5px 0">
                    <strong>Ticket: ${saleData.sale_number}</strong><br>
                    Date: ${new Date(saleData.sale_date).toLocaleString('fr-FR')}<br>
                    Client: ${saleData.customer_name || 'Client divers'}
                </p>
                
                <div class="line"></div>
                
                <table>
                    ${saleData.items.map(item => `
                        <tr>
                            <td>${item.product_name}</td>
                            <td class="text-right">x${item.quantity}</td>
                            <td class="text-right">${formatCurrency(item.total_price)}</td>
                        </tr>
                    `).join('')}
                </table>
                
                <div class="line"></div>
                
                <table>
                    <tr><td>Sous-total</td><td class="text-right">${formatCurrency(saleData.subtotal)}</td></tr>
                    ${saleData.discount > 0 ? `<tr><td>Remise</td><td class="text-right">-${formatCurrency(saleData.discount)}</td></tr>` : ''}
                    <tr><td>TVA (${saleData.tax_rate || 18}%)</td><td class="text-right">${formatCurrency(saleData.tax_amount || 0)}</td></tr>
                    <tr class="total"><td>TOTAL</td><td class="text-right">${formatCurrency(saleData.total_amount)}</td></tr>
                </table>
                
                <div class="line"></div>
                
                <p class="center" style="font-size:10px">
                    Merci de votre confiance !<br>
                    À bientôt !
                </p>
            </body>
            </html>
        `);
        
        ticketWindow.document.close();
        setTimeout(() => ticketWindow.print(), 500);
    }
}

window.TicketPrinter = TicketPrinter;