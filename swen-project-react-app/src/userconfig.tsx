import { useEffect, useState } from "react";
import { TrailData } from "./api";
import UserDataTable from "./components/tables/UserDataTable";
import type { UserRow } from "./components/tables/UserDataTable";
import AccountDataTable from "./components/modals/UserDataModal";
import { useMediaQuery } from "react-responsive";
import { Role, useAuth } from "./AuthContext";

interface User {
    user_id: string;
    username: string;
    email: string;
    role: Role;
    banned: boolean
}

export const stringToEnum: Record<string, number> = {
    "guest": 0,
    "user": 1,
    "trail_manager": 2,
    "admin": 3,
    "root_admin": 4,
};

type DeviceType = {
    children: React.ReactNode;
  }

  const Desktop = ({children}: DeviceType) => {
    const isDesktop = useMediaQuery({ minWidth: 1024 })
    return isDesktop ? children : null
  }
  const Mobile = ({children}: DeviceType) => {
    const isMobile = useMediaQuery({maxWidth: 1023})
    return isMobile ? children: null
  }

const Privileges = () => {
    const [userListData, setUserListData] = useState<Array<User>>([]);
    const [selectedUser, setSelectedUser] = useState<Array<User>>([]);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [loading, setLoading] = useState(true);

    const { getUsers } = TrailData();

    const {currentRole} = useAuth();


    const handleRowClick = (user: UserRow) => {
        setSelectedUser([user]);
        setIsModalOpen(true);
    }

    const handleModalClose = () => {
        setSelectedUser([]);
        setIsModalOpen(false);
    }
    

    const loadUsers = async () => {
        try {
            setLoading(true);
            const response = await getUsers();
            
            if (response.success) {
                const data: User[] = await response.json;
                
                if(currentRole == null) {
                    return;
                }

                const filteredUsers = data.filter((user) => stringToEnum[user.role] < currentRole).map((user) => ({
                        user_id: user.user_id,
                        username: user.username,
                        email: user.email,
                        role: stringToEnum[user.role],
                        banned: user.banned
                    }));

                setUserListData(
                    filteredUsers
                );
                
                //Only reloads selectedUser if a user is selected (when the modal is open)
                if (selectedUser[0] != undefined) {
                    const newSelectedUser = filteredUsers.find((user) => user.user_id === selectedUser[0].user_id);
                    console.log(newSelectedUser);
                    if (newSelectedUser != undefined) {
                        setSelectedUser([newSelectedUser]);
                    }
                }
            }
        } catch (error) {
            console.error("Error loading users:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadUsers();
    }, []);

    useEffect(() => {

    }, [selectedUser]);

    return (
        <><meta name="viewport" content="width=device-width initial-scale=1.0" /><div className="flex flex-col">

            <div className="w-full bg-[var(--color-button-secondary)]">
                <div className="font-semibold text-2xl p-2 ml-2 text-left"> User Configuration </div>
            </div>

            {/* Render users */}
            <div className="lg:p-4 p-2">
                <div className="pt-4 lg:m-4">
                    <UserDataTable data={userListData} loading={loading} onRefresh={loadUsers} onRowClick={handleRowClick} />
                </div>
            </div>
            {isModalOpen && <Mobile>
                <AccountDataTable data={selectedUser} onClose={handleModalClose} onRefresh={loadUsers}/>
            </Mobile>}
        </div></>
    );
};

export default Privileges;