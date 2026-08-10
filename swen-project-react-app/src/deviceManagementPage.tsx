import { useState, useEffect } from "react";
import { TrailData } from "./api";
import DeviceDataTable from "./components/tables/DeviceDataTable";
import { Granularity } from "./lib/apiTypes";
import DeviceModal from "./components/modals/DeviceModal";
import type { DeviceRow } from "./components/tables/DeviceDataTable";
import { Button } from "./components/templates/button.tsx";
import moment from "moment-timezone";

const DeviceManagementPage = () => {
    const [selectedDevice, setSelectedDevice] = useState<DeviceRow | null>(null);
    const [isModalOpen, setIsModalOpen] = useState(false);

    const handleRowClick = (device: DeviceRow) => {
        setSelectedDevice(device);
        setIsModalOpen(true);
    };

    const [loading, setLoading] = useState(false);
    const [devices, setDevices] = useState<DeviceRow[]>([]); //devices is an array of DeviceRow objects, defaults to an empty array
    const [areaData, setAreaData] = useState<Record<string, string[]>>({});
    const [trailData, setTrailData] = useState<{ id: number; name: string; device_id: number | null; }[]>([])
    
    const { getDeviceMetadata, getTrailLogs, getTrailMetadata, getAreaMetadata } = TrailData();
    
    const loadDevices = async () => {
        if (loading) return;
        try {
            setLoading(true); //Sets loading animation in element

            const metadataResponse = await getDeviceMetadata(); //Gets a or all device's meta data

            //if getDeviceMetadata fails, set devices (deviceRow[]) to an empty array
            if (!metadataResponse.success) {
                setDevices([]);
                return;
            }

            const metadata = await metadataResponse.json; //An array of device data; each element in the array is a collection of data representing a device
            console.log("Devices:", metadata);

            const deviceTrailMap: Record<number, number> = {};
            metadata.forEach((device: any) => {
                if (device.current_trail_id)
                    deviceTrailMap[device.current_trail_id] = device.id;
            })
            
            const trailMetadataResponse = await getTrailMetadata();

            let trails:{ id: number; name: string; device_id: number | null; }[] = [];
            const getTrailName = (trailId: number) => {
                const trail = trails.find(t => t.id === trailId);
                return trail ? trail.name : `Trail ${trailId}`;
                };
            if (trailMetadataResponse.success) {
                const trailData = await trailMetadataResponse.json;
                trails = trailData.map((trail: any) => {return {
                                ...trail,
                                device_id: deviceTrailMap[trail.id] ? deviceTrailMap[trail.id] : null}
                            });
                setTrailData(trails);
            }
            
            const trailIds = metadata.map((d: any) => d.id);

            const areaMetadataResponse = await getAreaMetadata();
            if (areaMetadataResponse.success) {
                const areaData = await areaMetadataResponse.json;
                const areaRecord: Record<string, string[]> = {}
                areaData.forEach((area: any) => {
                    areaRecord[area.name] = area.trail_ids.map((id: number) => {return getTrailName(id);});
                })
                setAreaData(areaRecord);
            }

            const today = moment().tz("America/New_York").startOf("day").subtract(1, "second").toDate();
            const oneWeekAgo = moment().tz("America/New_York").startOf("day").subtract(7, "days").toDate();

            const logsResponse = await getTrailLogs(
                trailIds,
                oneWeekAgo,
                today,
                Granularity.Day
            );

            if (!logsResponse.success) {
                setDevices([]);
                return;
            }

            const logs = await logsResponse.json;

            const deviceInformation = new Map<
                number,
                { count: number; }
            >();

            logs.forEach((log: any) => {
                const deviceId = log.device_id;

                const current =
                deviceInformation.get(deviceId) || {
                        count: 0
                    };

                current.count += log.count;

                deviceInformation.set(deviceId, current);
            });
            
            const devices: DeviceRow[] = metadata.map((device: any) => {
                const info = deviceInformation.get(device.id);

                return {
                    name: device.name,
                    id: device.id,
                    trailName: device.current_trail_id ? getTrailName(device.current_trail_id) : null,
                    weeklyCount: info ? info.count : 0,   // bug, retrieve from new api endpoint
                    firmware_version: device.firmware_version,
                    batteryStatus: device ? device.battery : 0,
                    lastUpdated: device.last_updated
                    ? new Date(device.last_updated * 1000).toLocaleDateString("en-US")
                    : null,
                };
            });
            
            setDevices(devices);
        } catch (error) {
            console.error("Error loading devices:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadDevices();
    }, []);


    return (
        <div className="flex flex-col">
            <div className="w-full bg-button-secondary flex justify-between items-center">
                    <div className="font-semibold text-2xl p-2 ml-2 text-left"> Device Management </div>
            </div>
                <div className="m-4 mb-0 relative pb-44 lg:pb-0">
                    <DeviceDataTable data={devices} loading={loading} onRowClick={handleRowClick} areaData={areaData}/>
                    <div className="lg:absolute bottom-30 lg:bottom-2 mt-3 left-2 right-2 flex flex-wrap justify-between lg:justify-start gap-2">
                        <Button
                            variant="primary"
                            onClick={() => {
                                setSelectedDevice(null);
                                setIsModalOpen(true);
                            }}
                        >
                            Create Device
                        </Button>
                        <Button
                            variant="primary"
                            onClick={() => {
                                loadDevices();
                            }}
                        >
                            Refresh Devices
                        </Button>
                    </div>
                </div>
            <DeviceModal
                isOpen={isModalOpen}
                deviceId={selectedDevice?.id ?? 0}
                onClose={() => setIsModalOpen(false)}
                onUpdate={loadDevices}
                trailData={trailData}
            />
        </div>
    );
}


export default DeviceManagementPage;