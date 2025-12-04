import evidently
from evidently.core.datasets import ColumnMapping
from evidently import Report
from evidently.presets import DataDriftPreset, RegressionPreset, DataSummaryPreset
from evidently.ui.workspace import Workspace, WorkspaceBase

# Dashboard components are not available in evidently 0.7.17
# from evidently.ui.dashboards import DashboardPanelCounter, DashboardPanelPlot, ReportFilter, PanelValue, PlotType, CounterAgg, TestSuitePanelType, DashboardPanelTestSuite
# from evidently.ui.renderer import WidgetSize

from abc import ABC, abstractmethod
import pandas as pd
from datetime import datetime


class GenerateReport(ABC):
    @abstractmethod
    def create_report(self, workspace, project, reference, current, column_mapping):
        pass

class DataDriftReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        data_drift_report = Report(metrics=[DataDriftPreset()], timestamp=datetime.now(), tags=["drift_rep"])
        data_drift_report.run(reference_data=reference, current_data=current)
        workspace.add_report(project_id=project.id, report=data_drift_report)
        return data_drift_report

class TargetDriftReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        # Using DataDriftPreset for target drift analysis
        target_drift_report = Report(metrics=[DataDriftPreset()], tags=["targetdrift_rep"])
        target_drift_report.run(reference_data=reference, current_data=current, column_mapping=column_mapping)
        workspace.add_report(project_id=project.id, report=target_drift_report)
        return target_drift_report

class DataQualityReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        # Using DataSummaryPreset for data quality analysis
        data_quality_report = Report(metrics=[DataSummaryPreset()], tags=["quality_rep"])
        data_quality_report.run(reference_data=reference, current_data=current)
        workspace.add_report(project_id=project.id, report=data_quality_report)
        return data_quality_report

class RegressionReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        regression_performance_report = Report(metrics=[RegressionPreset()], tags=["regression_rep"])
        regression_performance_report.run(reference_data=reference, current_data=current, column_mapping = column_mapping)
        workspace.add_report(project_id=project.id, report=regression_performance_report)
        return regression_performance_report

class ClassificationReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        pass

class DataDriftTestReport(GenerateReport):
    def create_report(self, workspace, project, reference, current, column_mapping):
        # Using DataDriftPreset as a test report alternative in evidently 0.7.17
        data_drift_test_report = Report(metrics=[DataDriftPreset()], tags=["drift_test"])
        data_drift_test_report.run(reference_data=reference, current_data=current)
        workspace.add_report(project_id=project.id, report=data_drift_test_report)
        return data_drift_test_report
 


class Monitoring:
    def __init__(self, strategy = DataDriftReport()):
        self._strategy = strategy
        self._workspace = None
        self._project = None

    def create_workspace(self, name:str):
        self._workspace = Workspace.create(name)
        return self._workspace
    
    def search_or_create_project(self, project_name:str, workspace: WorkspaceBase = None):
        if(self._workspace is None):
            self._workspace = workspace
        project_list = self._workspace.search_project(project_name=project_name)
        if(len(project_list) == 0):
            self._project = self._workspace.create_project(project_name)
        else:
            self._project = project_list[0]
        return self._project

    @property
    def current_strategy(self):
        return self._strategy
        
    @current_strategy.setter
    def set_strategy(self, strategy: DataDriftReport):
        self._strategy = strategy

    def execute_strategy(self, reference: pd.DataFrame, current: pd.DataFrame, workspace: WorkspaceBase = None, column_mapping : ColumnMapping = None):
        if(self._workspace is None):
            self._workspace = workspace
        report = self._strategy.create_report(self._workspace, self._project, reference, current, column_mapping)
        print("Report Created successfully!!")
        return report

    def add_dashboard_panel(self, project: evidently.ui.base.Project, panel_type: str, **kwargs):
        """
        Dashboard panel functionality is not available in evidently 0.7.17.
        This method is kept for backwards compatibility but will not create panels.
        """
        print(f"Note: Dashboard panel '{panel_type}' creation is not supported in evidently 0.7.17")
        print("Reports are available in the workspace UI.")

    def delete_dashboard(self, project: evidently.ui.base.Project):
        project.dashboard.panels = []
        project.save()
        print("Panels deleted!!")






