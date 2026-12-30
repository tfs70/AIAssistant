--************************** TotalSaleReportSum(Sales) ***************************
CREATE OR ALTER PROCEDURE [dbo].[TotalSaleReportSum]  
			@UserId int,
			@TenantIds varchar(200) = null,
			@VendorId int = 0,
			@SaleEmployeeIds as nvarchar(max) = null,
			@ProductIds as nvarchar(max) = null,
			@SaleManagerIds as nvarchar(max) = null,
			@AssistanceIds as nvarchar(max) = null,
			@SupervisorIds as nvarchar(max) = null,
			@AttendantIds as nvarchar(max) = null,
			@MarketerIds as nvarchar(max) = null,
			@SaleInvoiceDocumentStatusIds as nvarchar(max) = null,
			@SaleReturnDocumentStatusIds as nvarchar(max) = null,			
			@DeliveryConfirmationDocumentStatusIds as nvarchar(max) = null,
			@ProductCategoryIds as nvarchar(max) = null,
			@EmployeeIds as nvarchar(max) = null,
			@CustomerIds as nvarchar(max) = null,
			@LineIds as nvarchar(max) = null,
			@WarehouseIds as nvarchar(max) = null,
			@MarketingRouteIds as nvarchar(max) = null,
			@TransactionTypeIds as nvarchar(max) = null,
			@ExportTargetTypeIds as nvarchar(max) = null,
			@InvoiceActionTypeIds as nvarchar(max) = null,	
			@ExportedStatus int = 2,
			@Condition as nvarchar(max) = null,
			@FilerPromissoryNoteSigned int = 1,
			@ChangeFilterDate int = 1,
			@WeightUnit tinyint = 0,
			@FromDate Date = null,
			@ToDate Date = null,
			@Fetch int = 10,
			@Skip int = 0,
			@Order varchar(60) = null,
			@Lang char(2) = 'FA',
			@WithPaging bit = null,
			@TotalCount INT = NULL OUTPUT
As

SET NOCOUNT ON

Declare 
		@SQLStr nvarchar(max),
		@ltr nvarchar(2) = nchar(13)+nchar(10),
		@FieldLangName Nvarchar(100)=(select dbo.ReturnFieldName (@Lang));

Set @SQLStr = @ltr + '
	
select		SUM(Sale.TotalAmount) as SumOfTotalAmount, 
			SUM(Sale.GrossValue) as SumOfGrossValue, 
			SUM(Sale.DiscountValue) as SumOfDiscountValue,
			SUM(Sale.PromotionValue) as SumOfPromotionValue, 
			SUM(Sale.TaxValue) as SumOfTaxValue, 
			SUM(Sale.DutyValue) as SumOfDutyValue,
			SUM(Sale.TaxValue + Sale.DutyValue) as SumOfTaxAndDutyValue, 
			SUM(Sale.NetValue) as SumOfNetValue,
			SUM(SumOfModificationFactors) as TotalSumOfModificationFactors, 
			SUM(Sale.GrossValue - Sale.DiscountValue  - Sale.PromotionValue) as SumOfGrossValueAfterDiscountsValue,
			SUM(MUC.MajorMU) as SumOfMajorMU, SUM(MUC.MainMU) as SumOfMainMU, 
			SUM(MUC.MinorMU) as SumOfMinorMU,
			--SUM(CASE WHEN Sale.TransactionTypeCode IN (1650, 1651, 1652) THEN ((P.MinorWeight * Sale.TotalAmount)/1000) ELSE 0 END) as SumOfSaleInvoiceWeight, 
			--SUM(Weight) as SumOfSaleInvoiceWeight,
			SUM(CASE WHEN Sale.TransactionTypeCode IN (1650,1651,1652) THEN Weight * ' + CASE WHEN @WeightUnit = 2 THEN '1000' ELSE '1' END + ' ELSE 0 END) as SumOfSaleInvoiceWeight,
			SUM(case when Sale.TransactionTypeCode in (1650, 1651, 1652) then Sale.Volume else 0 end) as SumOfSaleInvoiceVolume,
			SUM(case when Sale.TransactionTypeCode in (1650, 1651, 1652) then (P.MinorNetWeight * Sale.TotalAmount) / ' + CASE WHEN @WeightUnit = 2 THEN '1000' ELSE '1000000' END + ' ELSE 0 END) as SumOfSaleInvoiceNetWeight,

			SUM(CASE WHEN Sale.TransactionTypeCode not in (1650, 1651, 1652) THEN Weight * ' + CASE WHEN @WeightUnit = 2 THEN '1000' ELSE '1' END + ' ELSE 0 END) as SumOfSaleReturnWeight,
			SUM(case when Sale.TransactionTypeCode not in (1650, 1651, 1652) then Sale.Volume else 0 end) as SumOfSaleReturnVolume,
			SUM(case when Sale.TransactionTypeCode not in (1650, 1651, 1652) then (P.MinorNetWeight * Sale.TotalAmount) / ' + CASE WHEN @WeightUnit = 2 THEN '1000' ELSE '1000000' END + ' ELSE 0 END) as SumOfSaleReturnNetWeight'+ @Ltr;

Set @SQLStr += @ltr + '
	
	from  (
		select	SIH.Id as HeaderId,
				SIH.DocumentDate,
				SIH.WarehouseId,
				SIH.VerifiedDate,
				SIH.DocumentStatusId,
				SIH.CustomerId,
				SIH.TenantIds,
				P.MainVendorId,
				SIH.LineId,
				SIH.MarketingRouteId,
				SIH.MarketerId,
				SIH.AttendantId,
				SIH.SupervisorId,
				SIH.SaleManagerId,
				SIH.AssistanceId,
				TT.Code as TransactionTypeCode,
				TT.'+@FieldLangName+' as TransactionTypeName,
				SID.ProductId,
				SID.TotalAmount,
				SID.GrossValue,
				SID.DiscountValue,
				SID.PromotionValue,
				SID.TaxValue,
				SID.DutyValue,
				(SID.TaxValue + SID.DutyValue) as TaxAndDutyValue,
				SID.NetValue,
				SID.Weight,
				SID.Volume,
				DC.DocumentStatusId as DeliveryConfirmationDocumentStatusId,
				isnull(SILD.SumOfModificationFactors,0) as SumOfModificationFactors,
				SIH.TransactionTypeId, P.CategoryId,
				SIH.ExportDate,
				SIH.IsExported,
				SIH.ExportTargetTypeId,
				SIH.InvoiceActionTypeId,
				SIH.ReferenceTaxUniqueCode,
				SIH.TaxUniqueCode

				from Sales.SaleInvoiceHeaders SIH  WITH(NOLOCK)'+ @Ltr;
	
Set @SQLStr += @ltr + '
		inner join Sales.SaleInvoiceDetails SID WITH(NOLOCK)
		on SID.HeaderId = SIH.Id

		inner join Common.Products P WITH(NOLOCK)
		on P.Id = SID.ProductId
			
		inner join Systm.TransactionTypes TT WITH(NOLOCK)
		on TT.Id = SIH.TransactionTypeId

		left join(
				select Top(1) DC.DocumentStatusId, SaleInvoiceId
	
				from  Transport.DeliveryConfirmation DC WITH(NOLOCK)

				inner join Systm.DocumentStatuses DCDS WITH(NOLOCK)
				on DCDS.Id = DC.DocumentStatusId

		) DC
		on DC.SaleInvoiceId = SIH.Id

		left join (
				select Sum(TE.EffectSign * EffectiveValue) as SumOfModificationFactors, SaleInvoiceDetailId
				
				from Sales.SaleInvoiceLinealDetails SLD WITH(NOLOCK)

				inner join Systm.TransactionElements TE WITH(NOLOCK)
				on TE.Id = SLD.TransactionElementId
				
				inner join Common.ModificationFactors MF WITH(NOLOCK)
				on MF.Id = TE.ModificationFactorId

				where MF.IsInRow = 0

				Group By SaleInvoiceDetailId

		) SILD
		on SILD.SaleInvoiceDetailId = SID.Id 
		
		Where 1 = 1 '+ @Ltr;

If (@SaleInvoiceDocumentStatusIds is not null and @SaleInvoiceDocumentStatusIds <> '')
	Set @SQLStr += ' AND SIH.DocumentStatusId in ('+@SaleInvoiceDocumentStatusIds+')' + @Ltr;

If (@ExportTargetTypeIds IS NOT NULL AND @ExportTargetTypeIds <> '')
	Set @SQLStr += ' AND SIH.ExportTargetTypeId in ('+@ExportTargetTypeIds+')'	
	
If (@InvoiceActionTypeIds IS NOT NULL AND @InvoiceActionTypeIds <> '')
	Set @SQLStr += ' AND SIH.InvoiceActionTypeId in ('+@InvoiceActionTypeIds+')'	

If (@ExportedStatus <> 2 AND @ExportedStatus = 1)
	Set @SQLStr += ' And SIH.IsExported = 1'	

If (@ExportedStatus <> 2 AND @ExportedStatus = 0)
	Set @SQLStr += ' And SIH.IsExported = 0'	

Set @SQLStr += @ltr + '
		union all

		select	SRH.Id as HeaderId,
				SRH.DocumentDate,
				SRH.WarehouseId,
				SRH.DeliveryManVerifiedDate as VerifiedDate,
				SRH.DocumentStatusId,
				SRH.CustomerId,
				SRH.TenantIds,
				P.MainVendorId,
				SRH.LineId,
				SIH.MarketingRouteId,
				SRH.MarketerId,
				SRH.AttendantId,
				SRH.SupervisorId,
				SRH.SaleManagerId,
				SRH.AssistanceId,
				TT.Code as TransactionTypeCode,
				TT.'+@FieldLangName+' as TransactionTypeName,
				SRD.ProductId,
				(-1 * case when TT.Code in (1680, 1682, 1683) then SRD.WarehouseKeeperTotalAmount else SRD.DeliveryManTotalAmount end) as TotalAmount,
				(-1 * SRD.GrossValue) as GrossValue,
				(-1 * SRD.DiscountValue) as DiscountValue,
				(-1 * SRD.PromotionValue) as PromotionValue,
				(-1 * SRD.TaxValue) as TaxValue,
				(-1 * SRD.DutyValue) as DutyValue,
				(-1 * (SRD.TaxValue + SRD.DutyValue)) as TaxAndDutyValue,
				(-1 * SRD.NetValue) as NetValue,
				(-1 * SRD.Weight) as Weight,
				(-1 * SRD.Volume) as Volume,
				null as DeliveryConfirmationDocumentStatusId,
				isnull(SRLD.SumOfModificationFactors,0) as SumOfModificationFactors,
				SRH.TransactionTypeId, P.CategoryId,
				SRH.ExportDate,
				SRH.IsExported,
				SRH.ExportTargetTypeId,
				SRH.InvoiceActionTypeId,
				SRH.ReferenceTaxUniqueCode,
				SRH.TaxUniqueCode

		from Sales.SaleReturnHeaders SRH WITH(NOLOCK)

		inner join Sales.SaleReturnDetails SRD WITH(NOLOCK)
		on SRD.HeaderId = SRH.Id

		inner join Common.Products P WITH(NOLOCK)
		on P.Id = SRD.ProductId

		inner join Systm.TransactionTypes TT WITH(NOLOCK)
		on TT.Id = SRH.TransactionTypeId

		left join Sales.SaleInvoiceDetails SID  WITH(NOLOCK)
		on SID.Id = SRD.SaleInvoiceDetailId

		left join Sales.SaleInvoiceHeaders SIH WITH(NOLOCK)
		on SIH.Id = SID.HeaderId

		left join (
				select Sum(TE.EffectSign * EffectiveValue) as SumOfModificationFactors, SaleReturnDetailId
				
				from Sales.SaleReturnLinealDetails SLD WITH(NOLOCK)

				inner join Systm.TransactionElements TE WITH(NOLOCK)
				on TE.Id = SLD.TransactionElementId
				
				inner join Common.ModificationFactors MF WITH(NOLOCK)
				on MF.Id = TE.ModificationFactorId

				where MF.IsInRow = 0

				Group By SaleReturnDetailId
		) SRLD
		on SRLD.SaleReturnDetailId = SRD.Id 
		where 1 = 1 '+ @Ltr;

If (@SaleReturnDocumentStatusIds is not null and @SaleReturnDocumentStatusIds <> '')
	Set @SQLStr += ' AND SRH.DocumentStatusId in ('+@SaleReturnDocumentStatusIds+')' + @Ltr;

If (@ExportTargetTypeIds IS NOT NULL AND @ExportTargetTypeIds <> '')
	Set @SQLStr += ' AND SRH.ExportTargetTypeId in ('+@ExportTargetTypeIds+')'	
	
If (@InvoiceActionTypeIds IS NOT NULL AND @InvoiceActionTypeIds <> '')
	Set @SQLStr += ' AND SRH.InvoiceActionTypeId in ('+@InvoiceActionTypeIds+')'	

If (@ExportedStatus <> 2 AND @ExportedStatus = 1)
	Set @SQLStr += ' And SRH.IsExported = 1'	

If (@ExportedStatus <> 2 AND @ExportedStatus = 0)
	Set @SQLStr += ' And SRH.IsExported = 0'	

Set @SQLStr += @ltr + ') as Sale'+ @Ltr;
	
Set @SQLStr += @ltr + '

	inner join Common.Products P WITH(NOLOCK)
	on P.Id = Sale.ProductId

	inner join Common.ProductMUTypes PMU WITH(NOLOCK)
	on PMU.Id = P.ProductMUTypeId

	left join dbo.SaleEmployeeView M WITH(NOLOCK) 
	on M.SaleEmployeeId = Sale.MarketerId

	left join dbo.SaleEmployeeView A WITH(NOLOCK)
	on A.SaleEmployeeId = Sale.AttendantId

	left join dbo.SaleEmployeeView S WITH(NOLOCK)
	on S.SaleEmployeeId = Sale.SupervisorId

	left join dbo.SaleEmployeeView SM WITH(NOLOCK)
	on SM.SaleEmployeeId = Sale.SaleManagerId

	left join dbo.SaleEmployeeView AST WITH(NOLOCK)
	on AST.SaleEmployeeId = Sale.AssistanceId

	cross Apply (
				select top(1) * From MeasurmentUnitConverter(PMU.Code,  Sale.TotalAmount,  P.MajorMainRatio, P.MainMinorRatio) 
	) as MUC

where 1=1' + @Ltr;

If (@TenantIds is not null and @TenantIds <> '')
	Set @SQLStr += ' And exists(select value from Openjson(Sale.TenantIds) Where Value in('+@TenantIds+'))' + @Ltr;

If (@VendorId is not null and @VendorId <> 0)
	Set @SQLStr += ' And Sale.VendorId = '''+CAST(@VendorId AS VARCHAR(MAX))+'''' + @Ltr;

If (@FromDate is not null and @FromDate <> '' and @ChangeFilterDate = 1)
	Set @SQLStr += ' And Sale.DocumentDate >= '''+CAST(@FromDate AS VARCHAR(MAX))+'''' + @Ltr;

If (@ToDate is not null and @ToDate <> '' and @ChangeFilterDate = 1)
	Set @SQLStr += ' And Sale.DocumentDate <= '''+CAST(@ToDate AS VARCHAR(MAX))+'''' + @Ltr;

If (@FromDate is not null and @FromDate <> '' and @ChangeFilterDate = 2)
	Set @SQLStr += ' And Sale.VerifiedDate >= '''+CAST(@FromDate AS VARCHAR(MAX))+'''' + @Ltr;

If (@ToDate is not null and @ToDate <> '' and @ChangeFilterDate = 2)
	Set @SQLStr += ' And Sale.VerifiedDate <= '''+CAST(@ToDate AS VARCHAR(MAX))+'''' + @Ltr;

If (@ProductIds is not null and @ProductIds <> '')
	Set @SQLStr += ' And Sale.ProductId in ('+@ProductIds+')' + @Ltr;

If (@ProductCategoryIds is not null and @ProductCategoryIds <> '')
	Set @SQLStr += ' And Sale.CategoryId in ('+@ProductCategoryIds+')'

If (@CustomerIds is not null and @CustomerIds <> '')
	Set @SQLStr += ' And Sale.CustomerId in ('+@CustomerIds+')' + @Ltr;
	
If (@SaleManagerIds is not null and @SaleManagerIds <> '')
	Set @SQLStr += ' And Sale.SaleManagerId in ('+@SaleManagerIds+')' + @Ltr;
	
If (@AssistanceIds is not null and @AssistanceIds <> '')
	Set @SQLStr += ' And Sale.AssistanceId in ('+@AssistanceIds+')' + @Ltr;
	
If (@SupervisorIds is not null and @SupervisorIds <> '')
	Set @SQLStr += ' And Sale.SupervisorId in ('+@SupervisorIds+')' + @Ltr;
	
If (@AttendantIds is not null and @AttendantIds <> '')
	Set @SQLStr += ' And Sale.AttendantId in ('+@AttendantIds+')' + @Ltr;
	
If (@MarketerIds is not null and @MarketerIds <> '')
	Set @SQLStr += ' And Sale.MarketerId in ('+@MarketerIds+')' + @Ltr;

If (@DeliveryConfirmationDocumentStatusIds is not null and @DeliveryConfirmationDocumentStatusIds <> '')
	Set @SQLStr += ' And (Sale.DeliveryConfirmationDocumentStatusId in ('+@DeliveryConfirmationDocumentStatusIds+') or Sale.DeliveryConfirmationDocumentStatusId is null)' + @Ltr;

If (@EmployeeIds is not null and @EmployeeIds <> '')
	Set @SQLStr += ' And (M.EmployeeId in ('+@EmployeeIds+') or 
						  A.EmployeeId in ('+@EmployeeIds+') or
						  S.EmployeeId in ('+@EmployeeIds+') or
						  SM.EmployeeId in ('+@EmployeeIds+') or
						  AST.EmployeeId in ('+@EmployeeIds+'))' + @Ltr;
	
If (@MarketingRouteIds is not null and @MarketingRouteIds <> '')
	Set @SQLStr += ' And Sale.MarketingRouteId in ('+@MarketingRouteIds+')' + @Ltr;
	
If (@TransactionTypeIds is not null and @TransactionTypeIds <> '')
	Set @SQLStr += ' And Sale.TransactionTypeId in ('+@TransactionTypeIds+')' + @Ltr;

If (@LineIds is not null and @LineIds <> '')
	Set @SQLStr += ' And Sale.LineId in ('+@LineIds+')' + @Ltr;

If (@WarehouseIds is not null and @WarehouseIds <> '')
	Set @SQLStr += ' And Sale.WarehouseId in ('+@WarehouseIds+')' + @Ltr;

If (@SaleEmployeeIds is not null and @SaleEmployeeIds <> '')
	Set @SQLStr += 'And (Sale.AssistanceId in ('+@SaleEmployeeIds+') 
					 or Sale.SaleManagerId in ('+@SaleEmployeeIds+')
					 or Sale.SupervisorId in ('+@SaleEmployeeIds+') 
					 or Sale.AttendantId in ('+@SaleEmployeeIds+') 
					 or Sale.MarketerId in ('+@SaleEmployeeIds+')) '+ @Ltr;
	
IF (@Condition <> '' AND @Condition IS NOT NULL)
		Set @SQLStr +=	'And (' + @Condition + ')' + @Ltr;


--Select @SQLStr;

EXECUTE sp_executesql @SQLStr;

GO
--************************** TotalSaleReportSum(Sales) ***************************