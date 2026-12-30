using System.Collections.Generic;

namespace Persis.ERP.ViewModels.Report
{
    public class TotalSaleReportConditionVM : BaseReportConditionVM
    {
        public int? VendorId { get; set; }
        public List<int> ProductIds { get; set; } = [];
        public List<int> ProductCategoryIds { get; set; } = [];
        public List<int> WarehouseIds { get; set; } = [];
        public List<int> SaleManagerIds { get; set; } = [];
        public List<int> SaleChannelIds { get; set; } = [];
        public List<int> AssistanceIds { get; set; } = [];
        public List<int> SupervisorIds { get; set; } = [];
        public List<int> AttendantIds { get; set; } = [];
        public List<int> MarketerIds { get; set; } = [];
        public List<int> EmployeeIds { get; set; } = [];
        public List<int> CustomerIds { get; set; } = [];
        public List<int> LineIds { get; set; } = [];
        public List<int> MarketingRouteIds { get; set; } = [];
        public List<int> SaleInvoiceDocumentStatusIds { get; set; } = [];
        public List<int> SaleReturnDocumentStatusIds { get; set; } = [];
        public List<int> DeliveryConfirmationDocumentStatusIds { get; set; } = [];
        public List<int> TransactionTypeIds { get; set; } = [];
        public List<int> ExportTargetTypeIds { get; set; } = [];
        public List<int> InvoiceActionTypeIds { get; set; } = [];
        public byte WeightUnit { get; set; } = 1;
        public bool WithPaging { get; set; } = true;
        /// <summary>
        /// 2 => All , 1 => Exported , 0 => NotExported
        /// </summary>
        public int ExportedStatus { get; set; }
        /// <summary>
        /// 1 => DocumentDate , 2 => VerifiedDateSaleInvoice
        /// </summary>
        public int ChangeFilterDate { get; set; }
        /// <summary>
        /// رسید توسط مشتری
        /// </summary>
        public bool PromissoryNoteSigned { get; set; } = false;
        /// <summary>
        /// 1 => Product , 2 => Sale
        /// </summary>
        public int ReportTypeBy { get; set; } = 1;
        /// <summary>
        /// 1 => All , 2 => RowReject , 3 => TotalReject
        /// </summary>
        public int RejectStatus { get; set; } = 1;
        public bool FirstTime { get; set; }
        public bool ShowEmployee { get; set; }
        public int PageItemId { get; set; }
        public int TotalItems { get; set; }
        public string PreviousSearch { get; set; }
        public List<int> VendorIds { get; set; }
        public List<int> BrandIds { get; set; }
        public int ChipsId { get; set; }
    }
}
